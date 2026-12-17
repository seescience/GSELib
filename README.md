<h1 align="center">
  &nbsp;GSELib
</h1>


[![License](https://img.shields.io/badge/License-MIT-teal.svg)](LICENSE.txt) [![Python](https://img.shields.io/badge/Python-3.14-22558a.svg?logo=python&color=22558a)](https://www.python.org/)
[![Tests](https://github.com/seescience/gselib/actions/workflows/tests.yml/badge.svg)](https://github.com/seescience/gselib/actions/workflows/tests.yml)
[![Docs](https://github.com/seescience/gselib/actions/workflows/docs.yml/badge.svg)](https://github.com/seescience/gselib/actions/workflows/docs.yml)

A collection of tools for GSECARS/SEES.

## Installation

```bash
pip install gselib                # base (no extras)
pip install 'gselib[cloud]'       # with Nextcloud support
pip install 'gselib[logbook]'     # with Google Docs logbook support
pip install 'gselib[converters]'  # with detector image conversion support
pip install 'gselib[all]'         # everything
```

## Modules

| Module | Extras | Documentation |
|---|---|---|
| `gselib.cloud` | `gselib[cloud]` | [Cloud](https://seescience.github.io/GSELib/cloud) |
| `gselib.ioc` | `no-extras` | [IOC](https://seescience.github.io/GSELib/ioc) |
| `gselib.logbook` | `gselib[logbook]` | [Logbook](https://seescience.github.io/GSELib/logbook) |
| `gselib.converters` | `gselib[converters]` | [Converters](https://seescience.github.io/GSELib/converters) |
| `gselib.utils` | `no-extras` | [Utils](https://seescience.github.io/GSELib/utils) |

## Contribution
Read more [here](CONTRIBUTING.md) for contribution guidance.

## License
GSELib is distributed under the MIT License. You should have received a [copy](LICENSE.txt) of the MIT License along with this program. If not, see https://mit-license.org/ for additional details.
