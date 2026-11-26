"""Stage: keyframes. One still image per shot (square, subject centred).

Square images can be cropped to both 9:16 and 16:9 later, so one image serves both
versions of the film. Cache key = prompt + style block + model + steps.
"""
import argparse
import base64
import time

import requests
from PIL import Image, ImageDraw, ImageFont

from pipeline.common import (OUT, is_cached, is_mock, load_storyboard, log_run, need_env,
                             retry, sha, write_meta)


def cloudflare_image(prompt, cfg, account_id, token):
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{cfg['model']}"

    def call():
        r = requests.post(url, timeout=180, headers={"Authorization": f"Bearer {token}"},
                          json={"prompt": prompt, "steps": cfg["steps"]})
        r.raise_for_status()
        return r.json()

    data = retry(call, label="cloudflare image")
    if not data.get("success", True):
        raise RuntimeError(f"Cloudflare error: {data.get('errors')}")
    return base64.b64decode(data["result"]["image"])


def mock_image(shot, out_path):
    """Placeholder picture: a warm gradient with the shot number."""
    n = int(shot["id"].split("_")[1])
    img = Image.new("RGB", (1024, 1024))
    px = img.load()
    for y in range(1024):
        for x in range(1024):
            px[x, y] = (200 - y // 12 + n * 3, 150 - y // 16, 90 + x // 14)
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 110)
    except OSError:
        font = ImageFont.load_default()
    d.text((512, 512), f"SHOT {n}", fill=(255, 245, 230), anchor="mm", font=font)
    img.save(out_path, "JPEG", quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="regenerate just this shot id")
    args = ap.parse_args()
    sb = load_storyboard()
    cfg = sb["config"]["keyframes"]
    style = sb["config"]["style_block"]
    folder = OUT / "keyframes"
    folder.mkdir(parents=True, exist_ok=True)
    if not is_mock():
        account, token = need_env("CLOUDFLARE_ACCOUNT_ID"), need_env("CLOUDFLARE_API_TOKEN")

    for shot in sb["shots"]:
        if args.only and shot["id"] != args.only:
            continue
        out = folder / f"{shot['id']}.jpg"
        prompt = f"{shot['image_prompt']}, {style}"
        key = sha({"prompt": prompt, **cfg, "mock": is_mock()})
        if is_cached(out, key):
            print(f"[keyframes] {shot['id']}: cache hit")
            continue
        print(f"[keyframes] {shot['id']}: generating ...")
        t0 = time.time()
        if is_mock():
            mock_image(shot, out)
        else:
            out.write_bytes(cloudflare_image(prompt, cfg, account, token))
        latency = time.time() - t0
        write_meta(out, key, prompt=prompt)
        log_run("keyframes", "mock-gradient" if is_mock() else cfg["model"],
                {"shot": shot["id"], "prompt": prompt, "steps": cfg["steps"]}, latency)
        print(f"  done in {latency:.1f}s")
        time.sleep(1 if not is_mock() else 0)


if __name__ == "__main__":
    main()
