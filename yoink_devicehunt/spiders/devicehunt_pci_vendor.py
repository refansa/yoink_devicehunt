# The MIT License
#
# Copyright (c) 2026 Muhammad Refansa Ali Muzky
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import scrapy
import datetime
from typing import Any, Iterator
from scrapy.http import Response
from yoink_devicehunt.items import DevicehuntVendorItem


class DeviceHuntPCIVendorSpider(scrapy.Spider):
    name: str = "devicehunt_pci_vendor"
    allowed_domains: list[str] = ["devicehunt.com"]
    start_urls: list[str] = ["https://devicehunt.com/vendors/pci"]
    custom_settings = {
        # Raise concurrency so all vendor-detail requests fire in parallel
        # instead of one at a time. Scrapy's async I/O (Twisted) handles
        # these concurrently without threads.
        "CONCURRENT_REQUESTS": 32,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 8,
        # AutoThrottle self-regulates the delay based on server latency,
        # so we don't need a fixed DOWNLOAD_DELAY that slows every request.
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 0.5,
        "AUTOTHROTTLE_MAX_DELAY": 10,
        "AUTOTHROTTLE_TARGET_CONCURRENCY": 4.0,
        "FEEDS": {
            # Export to a JSON Lines file inside the project root.
            # Use "overwrite": True to replace the file on each run (matches `-O` behavior).
            "output/devicehunt-pci-vendor.jsonl": {
                "format": "jsonlines",
                "encoding": "utf-8",
                "overwrite": True,
            },
        },
    }

    def parse(self, response: Response, **kwargs: Any) -> Iterator[Any]:
        """Parse the vendor listing page, yielding one item per vendor row."""
        data_source: str = "tbody.divide-y:nth-child(2) > tr"

        for vendor in response.css(data_source):
            yield DevicehuntVendorItem(
                vendor_id=vendor.css("td:nth-child(1) > a::text").get(default="").strip(),
                vendor_name=vendor.css("td:nth-child(2)::text").get(default="").strip(),
                source_url=response.url,
                scraped_at=datetime.datetime.now(),
            )

        next_page: str | None = response.css("a.inline-flex:nth-last-child(1)::attr(href)").get()
        if next_page is not None:
            yield response.follow(next_page, self.parse)
