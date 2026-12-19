import asyncio
from collections import defaultdict

import pytest

from metricq_sink_websocket.sink import Sink


def make_sink():
    sink = object.__new__(Sink)
    sink._subscriptions = defaultdict(set)
    sink._metadata = {}
    sink._suffix = None
    sink._subscribe_lock = asyncio.Lock()
    sink._mapping_lock = asyncio.Lock()
    sink._internal_name_by_primary_name = None
    return sink


@pytest.mark.asyncio
async def test_cancelled_subscribe_does_not_leave_a_dead_websocket_registered():
    sink = make_sink()
    ws = object()

    async def cancelled_subscribe(metrics, *args, **kwargs):
        raise asyncio.CancelledError()

    sink.subscribe = cancelled_subscribe

    with pytest.raises(asyncio.CancelledError):
        await sink.subscribe_ws(ws, ["metric"])

    assert ws not in sink._subscriptions["metric"]


@pytest.mark.asyncio
async def test_successful_subscribe_registers_the_websocket_and_metadata():
    sink = make_sink()
    ws = object()

    async def successful_subscribe(metrics, *args, **kwargs):
        return {"metrics": {"metric": {"unit": "count"}}}

    sink.subscribe = successful_subscribe

    metadata = await sink.subscribe_ws(ws, ["metric"])

    assert metadata == {"metric": {"unit": "count"}}
    assert sink._subscriptions["metric"] == {ws}
    assert sink._metadata["metric"] == {"unit": "count"}
