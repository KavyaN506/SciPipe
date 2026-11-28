
from pathlib import Path

import numpy as np
import uproot


def main() -> None:
    output_path = Path("data/sample/sample.root")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with uproot.recreate(output_path) as root_file:
        root_file["Events"] = {
            "event_id": np.array(
                [1001, 1002, 1003, 1004, 1005],
                dtype=np.int64,
            ),
            "energy_gev": np.array(
                [45.2, 62.8, 38.4, 91.7, 73.1],
                dtype=np.float32,
            ),
            "eta": np.array(
                [0.31, -1.12, 0.76, -0.42, 1.48],
                dtype=np.float32,
            ),
            "weight": np.array(
                [1.0, 0.95, 1.05, 1.0, 0.98],
                dtype=np.float32,
            ),
        }

    print(f"Sample ROOT file created: {output_path}")
    print("Tree: Events")
    print("Entries: 5")


if __name__ == "__main__":
    main()
