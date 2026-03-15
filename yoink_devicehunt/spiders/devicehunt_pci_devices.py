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
from yoink_devicehunt.items import DevicehuntDeviceItem


class DeviceHuntPCIDevicesSpider(scrapy.Spider):
    name: str = "devicehunt_pci_devices"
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
            "output/devicehunt-pci-devices.jsonl": {
                "format": "jsonlines",
                "encoding": "utf-8",
                "overwrite": True,
            },
        },
    }

    def parse(self, response: Response, **kwargs: Any) -> Iterator[Any]:
        """Parse the vendor listing page.

        For every vendor row, immediately yield a Request to the vendor
        detail page. All requests are dispatched concurrently by Scrapy's
        async scheduler — no threading needed. Then follow pagination.
        """
        data_source: str = "tbody.divide-y:nth-child(2) > tr"

        for vendor in response.css(data_source):
            vendor_id: str = vendor.css("td:nth-child(1) > a::text").get(default="").strip()
            vendor_name: str = vendor.css("td:nth-child(2)::text").get(default="").strip()
            vendor_url: str | None = vendor.css("td:nth-child(1) > a::attr(href)").get()

            if vendor_url:
                # Yield each detail request immediately — Scrapy schedules
                # all of them concurrently up to CONCURRENT_REQUESTS_PER_DOMAIN.
                # Context is forwarded via cb_kwargs so parse_devices doesn't
                # need to re-scrape vendor info from the detail page.
                yield response.follow(
                    vendor_url,
                    callback=self.parse_devices,
                    cb_kwargs={
                        "vendor_id": vendor_id,
                        "vendor_name": vendor_name,
                        "vendor_url": response.urljoin(vendor_url),
                    },
                )

        next_page: str | None = response.css("a.inline-flex:nth-last-child(1)::attr(href)").get()
        if next_page is not None:
            yield response.follow(next_page, self.parse)

    def parse_devices(
        self,
        response: Response,
        vendor_id: str,
        vendor_name: str,
        vendor_url: str,
        **kwargs: Any,
    ) -> Iterator[Any]:
        """Parse the device rows inside a vendor detail page.

        Receives vendor context via cb_kwargs so no extra request is needed.
        Skips pages where no devices are found. Also follows pagination on
        the detail page itself, carrying the same vendor context forward.
        """
        data_source: str = "#devices tbody.divide-y:nth-child(2) > tr"

        for device in response.css(data_source):
            # If no devices are found the page renders a notice paragraph
            # instead of table rows — skip it.
            if device.css("#devices p::text").get() is not None:
                continue

            yield DevicehuntDeviceItem(
                vendor_id=vendor_id,
                vendor_name=vendor_name,
                device_id=device.css("td:nth-child(4) > a::text").get(default="").strip(),
                device_name=device.css("td:nth-child(5)::text").get(default="").strip(),
                vendor_url=vendor_url,
                source_url=response.url,
                scraped_at=datetime.datetime.now(),
            )

        # Follow pagination on the detail page, carrying the same vendor
        # context forward so every page's items are correctly attributed.
        next_page: str | None = response.css("a.inline-flex:nth-last-child(1)::attr(href)").get()
        if next_page is not None:
            yield response.follow(
                next_page,
                callback=self.parse_devices,
                cb_kwargs={
                    "vendor_id": vendor_id,
                    "vendor_name": vendor_name,
                    "vendor_url": vendor_url,
                },
            )
