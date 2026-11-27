import os
import math
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from PIL import Image

class ResidualDenseBlock(nn.Module):
    def __init__(self, num_feat=64, num_grow_ch=32):
        super().__init__()
        self.conv1 = nn.Conv2d(num_feat, num_grow_ch, 3, 1, 1)
        self.conv2 = nn.Conv2d(num_feat + num_grow_ch, num_grow_ch, 3, 1, 1)
        self.conv3 = nn.Conv2d(num_feat + 2 * num_grow_ch, num_grow_ch, 3, 1, 1)
        self.conv4 = nn.Conv2d(num_feat + 3 * num_grow_ch, num_grow_ch, 3, 1, 1)
        self.conv5 = nn.Conv2d(num_feat + 4 * num_grow_ch, num_feat, 3, 1, 1)
        self.lrelu = nn.LeakyReLU(negative_slope=0.2, inplace=True)

    def forward(self, x):
        x1 = self.lrelu(self.conv1(x))
        x2 = self.lrelu(self.conv2(torch.cat((x, x1), 1)))
        x3 = self.lrelu(self.conv3(torch.cat((x, x1, x2), 1)))
        x4 = self.lrelu(self.conv4(torch.cat((x, x1, x2, x3), 1)))
        x5 = self.conv5(torch.cat((x, x1, x2, x3, x4), 1))
        return x5 * 0.2 + x

class RRDB(nn.Module):
    def __init__(self, num_feat=64, num_grow_ch=32):
        super().__init__()
        self.rdb1 = ResidualDenseBlock(num_feat, num_grow_ch)
        self.rdb2 = ResidualDenseBlock(num_feat, num_grow_ch)
        self.rdb3 = ResidualDenseBlock(num_feat, num_grow_ch)

    def forward(self, x):
        out = self.rdb1(x)
        out = self.rdb2(out)
        out = self.rdb3(out)
        return out * 0.2 + x

class RRDBNet(nn.Module):
    def __init__(self, num_in_ch=3, num_out_ch=3, scale=4, num_feat=64, num_block=23, num_grow_ch=32):
        super().__init__()
        self.scale = scale
        self.conv_first = nn.Conv2d(num_in_ch, num_feat, 3, 1, 1)
        self.body = nn.Sequential(*[RRDB(num_feat, num_grow_ch) for _ in range(num_block)])
        self.conv_body = nn.Conv2d(num_feat, num_feat, 3, 1, 1)
        self.conv_up1 = nn.Conv2d(num_feat, num_feat, 3, 1, 1)
        self.conv_up2 = nn.Conv2d(num_feat, num_feat, 3, 1, 1)
        self.conv_hr = nn.Conv2d(num_feat, num_feat, 3, 1, 1)
        self.conv_last = nn.Conv2d(num_feat, num_out_ch, 3, 1, 1)
        self.lrelu = nn.LeakyReLU(negative_slope=0.2, inplace=True)

    def forward(self, x):
        feat = self.conv_first(x)
        body_feat = self.conv_body(self.body(feat))
        feat = feat + body_feat
        feat = self.lrelu(self.conv_up1(F.interpolate(feat, scale_factor=2, mode='nearest')))
        feat = self.lrelu(self.conv_up2(F.interpolate(feat, scale_factor=2, mode='nearest')))
        out = self.conv_last(self.lrelu(self.conv_hr(feat)))
        return out

class RealESRGANUpscaler:
    def __init__(self, model_path=None, tile_size=256, tile_pad=10, device=None):
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)
            
        if model_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            model_path = os.path.join(base_dir, "models", "RealESRGAN_x4plus.pth")
            
        self.scale = 4
        self.tile_size = tile_size
        self.tile_pad = tile_pad
        self.model = RRDBNet(num_in_ch=3, num_out_ch=3, scale=4, num_feat=64, num_block=23, num_grow_ch=32)
        
        checkpoint = torch.load(model_path, map_location=self.device, weights_only=False)
        loadnet = checkpoint['params_ema'] if 'params_ema' in checkpoint else checkpoint['params']
        self.model.load_state_dict(loadnet, strict=True)
        self.model.to(self.device)
        self.model.eval()

    def enhance(self, pil_image):
        """Enhances a PIL Image 4x using tiled inference."""
        img = pil_image.convert("RGB")
        img_np = np.array(img, dtype=np.float32) / 255.0
        # Convert HWC to CHW tensor
        img_t = torch.from_numpy(img_np.transpose((2, 0, 1))).unsqueeze(0).to(self.device)

        batch, channel, height, width = img_t.shape
        output_height = height * self.scale
        output_width = width * self.scale
        output_t = torch.zeros((batch, channel, output_height, output_width), dtype=img_t.dtype, device=self.device)

        tiles_x = math.ceil(width / self.tile_size)
        tiles_y = math.ceil(height / self.tile_size)

        with torch.no_grad():
            for y in range(tiles_y):
                for x in range(tiles_x):
                    # Coordinates of input tile
                    ofs_x = x * self.tile_size
                    ofs_y = y * self.tile_size
                    input_start_x = max(ofs_x - self.tile_pad, 0)
                    input_end_x = min(ofs_x + self.tile_size + self.tile_pad, width)
                    input_start_y = max(ofs_y - self.tile_pad, 0)
                    input_end_y = min(ofs_y + self.tile_size + self.tile_pad, height)

                    input_tile = img_t[:, :, input_start_y:input_end_y, input_start_x:input_end_x]
                    output_tile = self.model(input_tile)

                    # Output tile valid region
                    out_start_x = ofs_x * self.scale
                    out_end_x = min((ofs_x + self.tile_size) * self.scale, output_width)
                    out_start_y = ofs_y * self.scale
                    out_end_y = min((ofs_y + self.tile_size) * self.scale, output_height)

                    # Offset within the output tile accounting for padding
                    pad_start_x = (ofs_x - input_start_x) * self.scale
                    pad_end_x = pad_start_x + (out_end_x - out_start_x)
                    pad_start_y = (ofs_y - input_start_y) * self.scale
                    pad_end_y = pad_start_y + (out_end_y - out_start_y)

                    output_t[:, :, out_start_y:out_end_y, out_start_x:out_end_x] = output_tile[:, :, pad_start_y:pad_end_y, pad_start_x:pad_end_x]

        output_np = output_t.squeeze(0).clamp(0, 1).cpu().numpy().transpose((1, 2, 0))
        output_u8 = (output_np * 255.0).round().astype(np.uint8)
        return Image.fromarray(output_u8, mode="RGB")
