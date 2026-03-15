# yoink_devicehunt

A [Scrapy](https://scrapy.org/) project that scrapes PCI and USB hardware data from [DeviceHunt](https://devicehunt.com) and exports it as JSONL files. A bonus utility script parses the standard `pci.ids` flat-file format into the same JSONL shape.

## Features

- Scrapes the DeviceHunt homepage for summary metrics (vendor/device counts per category)
- Scrapes all PCI vendors and their devices from DeviceHunt
- Scrapes all USB vendors and their devices from DeviceHunt
- Parses a local `pci.ids` file into flat, self-contained JSONL records (vendors, devices, and subsystems)
- Polite crawling out of the box: `robots.txt` is obeyed, AutoThrottle is enabled, and concurrency is capped per domain

## Requirements

- Python 3.14+
- [uv](https://github.com/astral-sh/uv) (dependency manager / runner)

## Installation

```sh
uv sync
```

## Usage

### Run all spiders

```sh
make run
# or directly:
uv run ./yoink_devicehunt/run_spiders.py
```

All five spiders run concurrently inside a single Scrapy `CrawlerProcess`. Output files are written to the `output/` directory.

### Run a single spider

```sh
uv run scrapy crawl <spider_name>
```

Available spider names:

| Spider name | Source | Output file |
|---|---|---|
| `devicehunt` | DeviceHunt homepage | `output/devicehunt-metrics.jsonl` |
| `devicehunt_pci_vendor` | DeviceHunt PCI vendor listing | `output/devicehunt-pci-vendor.jsonl` |
| `devicehunt_pci_devices` | DeviceHunt PCI vendor detail pages | `output/devicehunt-pci-devices.jsonl` |
| `devicehunt_usb_vendor` | DeviceHunt USB vendor listing | `output/devicehunt-usb-vendor.jsonl` |
| `devicehunt_usb_devices` | DeviceHunt USB vendor detail pages | `output/devicehunt-usb-devices.jsonl` |

### Parse a `pci.ids` file

```sh
# defaults: reads pci.ids next to the script, writes output/pci.jsonl
uv run python parse_pci_ids.py

# explicit paths
uv run python parse_pci_ids.py path/to/pci.ids path/to/output.jsonl
```

A copy of `pci.ids` can be obtained from the [pciids project](https://pci-ids.ucw.cz/).

## Output schemas

### `devicehunt-metrics.jsonl`

```jsonc
{
  "category":   "PCI Vendors",
  "count":      "2,496",
  "source_url": "https://devicehunt.com",
  "scraped_at": "2025-01-01T00:00:00"
}
```

### `devicehunt-pci-vendor.jsonl` / `devicehunt-usb-vendor.jsonl`

```jsonc
{
  "vendor_id":   "8086",
  "vendor_name": "Intel Corporation",
  "source_url":  "https://devicehunt.com/vendors/pci",
  "scraped_at":  "2025-01-01T00:00:00"
}
```

### `devicehunt-pci-devices.jsonl` / `devicehunt-usb-devices.jsonl`

```jsonc
{
  "vendor_id":   "8086",
  "vendor_name": "Intel Corporation",
  "vendor_url":  "https://devicehunt.com/view/type/pci/vendor/8086",
  "device_id":   "1234",
  "device_name": "Some Device",
  "source_url":  "https://devicehunt.com/view/type/pci/vendor/8086",
  "scraped_at":  "2025-01-01T00:00:00"
}
```

### `pci.jsonl`

Every record is fully self-contained. `device_id`, `device_name`, `subvendor_id`, `subdevice_id`, and `subsystem_name` are `null` when not applicable.

```jsonc
{
  "vendor_id":      "8086",
  "vendor_name":    "Intel Corporation",
  "device_id":      "1234",
  "device_name":    "Some Device",
  "subvendor_id":   "1028",
  "subdevice_id":   "0001",
  "subsystem_name": "Some Subsystem"
}
```

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgements

This project was developed with assistance from an AI coding agent (Claude by Anthropic).
All code has been reviewed and is maintained by the project author.
