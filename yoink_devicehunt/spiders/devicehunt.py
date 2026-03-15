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
from yoink_devicehunt.items import DevicehuntMetricItem


class DeviceHuntSpider(scrapy.Spider):
    name: str = "devicehunt"
    allowed_domains: list[str] = ["devicehunt.com"]
    start_urls: list[str] = ["https://devicehunt.com"]
    custom_settings = {
        "FEEDS": {
            # Export to a JSON Lines file inside the project root.
            # Use "overwrite": True to replace the file on each run (matches `-O` behavior).
            "output/devicehunt-metrics.jsonl": {
                "format": "jsonlines",
                "encoding": "utf-8",
                "overwrite": True,
            },
        }
    }

    def parse(self, response: Response, **kwargs: Any) -> Iterator[Any]:
        data_source: str = ".grid-cols-2 > a"

        for data in response.css(data_source):
            yield DevicehuntMetricItem(
                category=data.css("div.uppercase::text").get(default="").strip(),
                count=data.css("div.tabular-nums::text").get(default="").strip(),
                source_url=response.url,
                scraped_at=datetime.datetime.now(),
            )
