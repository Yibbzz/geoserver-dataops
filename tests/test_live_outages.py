"""What the daily live checks take for an outage (tests/live_outages.py), and its badge."""

import pytest

from live_badges import results
from live_outages import PREFIX, outage


@pytest.mark.parametrize("line", [
    "sites: failed: can't reach https://download.geofabrik.de: Max retries exceeded (Caused by ReadTimeoutError(\"Read timed out. (read timeout=60)\"))",
    "sites: failed: can't reach https://overpass-api.de/api/interpreter: (Caused by NewConnectionError(\"[Errno 101] Network is unreachable\"))",
    "sites: failed: https://tnmaccess.nationalmap.gov/api/v1 answered HTTP 504 for National Elevation Dataset (NED) 1/3 arc-second's files",
    "sites: failed: https://overpass-api.de/api/interpreter is busy (HTTP 502); the next run tries again",
])
def test_an_outage(line):
    assert outage("some progress\n" + line) == line


@pytest.mark.parametrize("line", [
    "sites: failed: the National Map has no National Structures Dataset (NSD) files in [-77.05, 38.88] as GeoPackage",
    "sites: failed: https://example.org answered HTTP 404",
    "sites: failed: https://example.org answered HTTP 500",
    "sites: failed: can't reach https://gone.example.org: (Caused by NameResolutionError(\"Failed to resolve\")) timed out",
    "sites: failed: can't reach https://example.org: (Caused by SSLError(CERTIFICATE_VERIFY_FAILED))",
    "can't reach https://example.org: timed out\nsites: failed: column geom does not exist",
])
def test_a_failure_is_not_an_outage(line):
    assert outage(line) is None


def test_badges_tell_an_outage_from_a_skip(tmp_path):
    xml = tmp_path / "live.xml"
    xml.write_text(f"""<testsuites><testsuite>
        <testcase name="test_live_source[geofabrik]"><skipped message="{PREFIX}timed out"/></testcase>
        <testcase name="test_live_source[usgs]"><skipped message="GDAL not installed"/></testcase>
        <testcase name="test_live_source[ckan]"><failure/></testcase>
        <testcase name="test_live_source[wfs]"/>
    </testsuite></testsuites>""")
    assert results([str(xml)]) == {"geofabrik": "unreachable", "usgs": "not run", "ckan": "failing", "wfs": "passing"}
