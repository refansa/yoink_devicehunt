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

# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy
import datetime


class DevicehuntMetricItem(scrapy.Item):
    """Yielded by DeviceHuntSpider (devicehunt).

    Represents a single summary metric from the DeviceHunt homepage,
    e.g. { category: "PCI Vendors", count: "2,496" }.
    """
    category:   scrapy.Field = scrapy.Field()  # str
    count:      scrapy.Field = scrapy.Field()  # str
    source_url: scrapy.Field = scrapy.Field()  # str
    scraped_at: scrapy.Field = scrapy.Field()  # datetime.datetime


class DevicehuntVendorItem(scrapy.Item):
    """Yielded by DeviceHuntPCIVendorSpider (devicehunt_pci_vendor).

    Represents a single vendor row from the PCI vendor listing.
    """
    vendor_id:   scrapy.Field = scrapy.Field()  # str
    vendor_name: scrapy.Field = scrapy.Field()  # str
    source_url:  scrapy.Field = scrapy.Field()  # str
    scraped_at:  scrapy.Field = scrapy.Field()  # datetime.datetime


class DevicehuntDeviceItem(scrapy.Item):
    """Yielded by DeviceHuntPCIDevicesSpider (devicehunt_pci_devices).

    Represents a single device row from a PCI vendor detail page.
    Carries vendor context so every record is self-contained.
    """
    vendor_id:   scrapy.Field = scrapy.Field()  # str
    vendor_name: scrapy.Field = scrapy.Field()  # str
    vendor_url:  scrapy.Field = scrapy.Field()  # str
    device_id:   scrapy.Field = scrapy.Field()  # str
    device_name: scrapy.Field = scrapy.Field()  # str
    source_url:  scrapy.Field = scrapy.Field()  # str
    scraped_at:  scrapy.Field = scrapy.Field()  # datetime.datetime
