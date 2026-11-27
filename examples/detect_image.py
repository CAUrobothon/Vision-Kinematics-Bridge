"""실험 사진 한 장을 배치 16으로 검출하고 키네마틱스용 Scene JSON을 출력한다."""

import argparse
from pathlib import Path

import cv2

from vision_interface import CubevisionSource, SyntheticPixelToWorld, localize


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, nargs="?", default=Path(__file__).with_name("batch16_run864.png"))
    parser.add_argument("--synthetic-mm", action="store_true", help="키네마틱스 모의실험용 mm 좌표도 계산")
    args = parser.parse_args()

    frame = cv2.imread(str(args.image), cv2.IMREAD_COLOR)
    if frame is None:
        parser.error(f"사진을 읽을 수 없습니다: {args.image}")
    scene = CubevisionSource(lambda: frame).get_scene()
    if args.synthetic_mm:
        scene = localize(scene, SyntheticPixelToWorld())
    print(scene.to_json(indent=2))


if __name__ == "__main__":
    main()
