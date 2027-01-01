# Contributing to JManager

Forks and community contributions are welcome!

## License Terms (GNU GPL v3.0)
This project is licensed under the **GNU General Public License v3.0** (`LICENSE`).
When you fork, modify, or redistribute JManager:
1. Keep existing copyright notices and `LICENSE` intact.
2. Clearly document what you modified and give credit to upstream contributors.
3. Distribute any modified versions or ports under **GPL-3.0** with full source code available.

## Adding a New ODU Device Profile
1. Copy `profiles/template_custom.pl` to `profiles/<your_model>.pl`.
2. Fill in `%PROFILE`, `%FEATURES`, `%THERMAL_META`, `adapter_get`, and `adapter_set`.
3. Verify locally before submitting a PR:
   ```bash
   python3 scripts/build.py --profile <your_model>
   python3 tests/verify_repo.py
   ```
4. Never commit personal device identifiers (IMEI, IMSI, ICCID, MSISDN, MAC addresses), carrier firmware binaries, or passwords.
