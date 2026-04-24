from dataclasses import replace

import pytest

from simulation_layer.examples.fixtures import build_default_framework, build_example_simulation_packet
from simulation_layer.io.serde import simulation_packet_from_dict


def test_example_packet_validates() -> None:
    packet = build_example_simulation_packet()
    packet.validate()


def test_framework_weights_must_sum_to_one() -> None:
    framework = build_default_framework()
    framework.criteria[0] = replace(framework.criteria[0], weight=0.3)
    with pytest.raises(ValueError, match="sum to 1.0"):
        framework.validate()


def test_simulation_packet_requires_two_to_five_scenarios() -> None:
    packet = build_example_simulation_packet()
    packet.scenarios = packet.scenarios[:1]
    with pytest.raises(ValueError, match="between 2 and 5"):
        packet.validate()


def test_simulation_packet_requires_aligned_time_horizons() -> None:
    packet = build_example_simulation_packet()
    packet.scenarios[1] = replace(packet.scenarios[1], time_horizon="30d")
    with pytest.raises(ValueError, match="same time_horizon basis"):
        packet.validate()


def test_simulation_packet_round_trips_through_dict_loader() -> None:
    packet = build_example_simulation_packet()
    reloaded = simulation_packet_from_dict(packet.to_dict())

    assert reloaded.to_dict() == packet.to_dict()
    assert reloaded.lineage.lineage_id == packet.lineage.lineage_id
