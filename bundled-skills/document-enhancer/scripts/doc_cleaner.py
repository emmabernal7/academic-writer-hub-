import numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageChops

DETECT_HEIGHT = 800
MIN_PAGE_AREA_RATIO = 0.15

def order_points(pts):
    """Order 4 points as top-left, top-right, bottom-right, bottom-left."""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def four_point_transform(img_pil, pts):
    """Performs perspective warp given 4 points."""
    rect = order_points(pts)
    (tl, tr, br, bl) = rect
    max_width = max(1, int(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl))))
    max_height = max(1, int(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl))))
    quad_data = (tl[0], tl[1], bl[0], bl[1], br[0], br[1], tr[0], tr[1])
    return img_pil.transform(
        (max_width, max_height),
        Image.Transform.QUAD,
        quad_data,
        resample=Image.Resampling.BILINEAR
    )

def find_page_quad(img_pil):
    """Locate the document corners in full-resolution coordinates, or None."""
    orig_w, orig_h = img_pil.size
    scale = min(1.0, DETECT_HEIGHT / orig_h)
    if scale < 1.0:
        small_w = max(1, int(orig_w * scale))
        small_h = max(1, int(orig_h * scale))
        small = img_pil.resize((small_w, small_h), Image.Resampling.BILINEAR)
    else:
        small = img_pil
        small_w, small_h = orig_w, orig_h

    rgb = np.asarray(small.convert("RGB"), dtype=np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    max_c = np.maximum(np.maximum(r, g), b)
    min_c = np.minimum(np.minimum(r, g), b)

    mask = (max_c >= 100.0) & ((max_c - min_c) <= (60.0 / 255.0) * max_c)
    mask_img = Image.fromarray((mask.astype(np.uint8) * 255), mode="L")
    opened = mask_img.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    closed = opened.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))

    eroded = closed.filter(ImageFilter.MinFilter(3))
    boundary = ImageChops.difference(closed, eroded)

    ys, xs = np.where(np.asarray(boundary) > 0)
    if len(xs) < 4:
        return None

    pts = np.column_stack([xs, ys]).astype(np.float32)
    start_idx = np.lexsort((pts[:, 0], pts[:, 1]))[0]
    start = pts[start_idx]
    diff = pts - start
    angles = np.arctan2(diff[:, 1], diff[:, 0])
    dists = np.hypot(diff[:, 0], diff[:, 1])
    order = np.lexsort((-dists, angles))
    sorted_pts = pts[order]

    hull = [start, sorted_pts[0]]
    for p in sorted_pts[1:]:
        while len(hull) >= 2:
            v1 = hull[-1] - hull[-2]
            v2 = p - hull[-1]
            cross = v1[0] * v2[1] - v1[1] * v2[0]
            if cross <= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    hull = np.array(hull, dtype=np.float32)

    diffs = np.diff(np.vstack([hull, hull[0]]), axis=0)
    perim = np.sum(np.hypot(diffs[:, 0], diffs[:, 1]))

    def point_line_distance(pts_arr, p1, p2):
        diff_l = p2 - p1
        norm_l = np.hypot(diff_l[0], diff_l[1])
        if norm_l < 1e-6:
            return np.hypot(pts_arr[:, 0] - p1[0], pts_arr[:, 1] - p1[1])
        return np.abs(diff_l[0] * (p1[1] - pts_arr[:, 1]) - (p1[0] - pts_arr[:, 0]) * diff_l[1]) / norm_l

    def dp(pts_arr, eps):
        if len(pts_arr) <= 2:
            return pts_arr
        dists_arr = point_line_distance(pts_arr[1:-1], pts_arr[0], pts_arr[-1])
        if len(dists_arr) == 0:
            return pts_arr
        dmax_i = np.argmax(dists_arr) + 1
        if dists_arr[dmax_i - 1] > eps:
            r1 = dp(pts_arr[:dmax_i + 1], eps)
            r2 = dp(pts_arr[dmax_i:], eps)
            return np.vstack((r1[:-1], r2))
        return np.array([pts_arr[0], pts_arr[-1]])

    closed_hull = np.vstack([hull, hull[0]])
    approx = dp(closed_hull, 0.02 * perim)
    if np.allclose(approx[0], approx[-1]):
        approx = approx[:-1]

    if len(approx) != 4:
        return None

    x_coords, y_coords = approx[:, 0], approx[:, 1]
    area = 0.5 * np.abs(np.dot(x_coords, np.roll(y_coords, 1)) - np.dot(y_coords, np.roll(x_coords, 1)))
    if area < MIN_PAGE_AREA_RATIO * small_w * small_h:
        return None

    return approx / scale

def clean_scanned_page(img_pil, dpi=200, deskew=True, binarize=True):
    """Deskew, remove shadows, whiten background and binarize document page."""
    if deskew:
        quad = find_page_quad(img_pil)
        warped = four_point_transform(img_pil, quad) if quad is not None else img_pil
    else:
        warped = img_pil

    if not binarize:
        return warped

    gray = warped.convert("L")
    radius = max(1.0, (dpi / 200.0) * 3.5)
    blurred = gray.filter(ImageFilter.GaussianBlur(radius=radius))
    arr_g = np.asarray(gray, dtype=np.int16)
    arr_b = np.asarray(blurred, dtype=np.int16)
    # Adaptive Gaussian threshold
    binary = np.where(arr_g > (arr_b - 10), 255, 0).astype(np.uint8)

    median_size = 3 if dpi < 300 else 5
    clean = Image.fromarray(binary, mode="L").filter(ImageFilter.MedianFilter(size=median_size))
    return clean.convert("1")
