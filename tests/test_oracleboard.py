"""
Integration tests for the OracleBoard Intelligent Contract.

Run with GenLayer's integration test runner against a running localnet/studio
node with an LLM provider configured:

    pip install genlayer-test
    gltest tests/test_oracleboard.py

These tests exercise both consensus-evaluation code paths end to end
(dossier -> consensus memo, and round-update -> re-review memo) and assert
that a structurally valid memo is stored on-chain by each path. LLM output is
non-deterministic, so assertions check structure/allowed values rather than
exact text.
"""

import json

from gltest import accounts, get_contract_factory
from gltest.assertions import tx_execution_succeeded, tx_execution_failed

ALLOWED_RECOMMENDATIONS = {
    "STRONG_INVEST", "INVEST", "WATCHLIST",
    "MORE_DILIGENCE", "PASS", "HIGH_RISK_PASS",
}
ALLOWED_RISK_LEVELS = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
ALLOWED_CONFIDENCE = {"LOW", "MODERATE", "HIGH"}


def _deploy_with_dossier(startup_id: str):
    founder = accounts[1]
    outsider = accounts[2]

    factory = get_contract_factory("OracleBoard")
    contract = factory.deploy(account=founder, args=[])

    create_result = contract.create_startup_dossier(
        args=[
            startup_id,
            "Acme Robotics",
            "Warehouse picking robots for mid-size 3PLs",
            "Robotics",
            "Seed",
            "Jane Founder",
            founder.address,
            "https://acme-robotics.example",
            "ipfs://deck-ref",
            "0x" + "ab" * 32,
            "MRR $40k, 12% MoM growth",
            "Ship gen-2 arm by Q3",
            "$4B warehouse automation TAM",
            "Two funded competitors, no direct feature parity",
            "$2,000,000",
            "Seed",
            "Hiring + hardware NRE",
            "Hardware supply chain concentration risk",
        ],
    )
    assert tx_execution_succeeded(create_result)
    return contract, founder, outsider


def _assert_memo_structure(memo: dict):
    assert memo["recommendation"] in ALLOWED_RECOMMENDATIONS
    assert memo["risk_level"] in ALLOWED_RISK_LEVELS
    assert memo["confidence"] in ALLOWED_CONFIDENCE
    for score_field in (
        "market_score", "founder_score", "execution_score", "traction_score",
        "business_model_score", "defensibility_score", "investment_score",
    ):
        assert 0 <= memo[score_field] <= 100
    assert memo["memo_summary"]
    assert memo["diligence_disclaimer"]


def test_consensus_evaluation_stores_memo():
    contract, _founder, _outsider = _deploy_with_dossier("acme-robotics-1")

    eval_result = contract.start_consensus_evaluation(args=["acme-robotics-1"])
    assert tx_execution_succeeded(eval_result)

    state = json.loads(contract.get_startup(args=["acme-robotics-1"]))
    assert state["evaluation"] is not None
    _assert_memo_structure(state["evaluation"])
    assert state["dossier"]["review_status"] == "MEMO_READY"
    assert state["dossier"]["final_recommendation"] in ALLOWED_RECOMMENDATIONS


def test_rereview_stores_memo_and_requires_founder_authorization():
    contract, founder, outsider = _deploy_with_dossier("acme-robotics-2")

    assert tx_execution_succeeded(
        contract.start_consensus_evaluation(args=["acme-robotics-2"])
    )

    # An outsider impersonating the founder must be rejected.
    unauthorized = contract.connect(outsider).submit_round_update(
        args=[
            "acme-robotics-2",
            "update-1",
            outsider.address,
            "METRICS_UPDATE",
            "MRR $90k",
            "Shipped gen-2 arm",
            "ipfs://new-evidence",
            "We hit our milestones",
            "Requesting upgrade",
        ],
    )
    assert tx_execution_failed(unauthorized)

    # The founder of record can submit new evidence and trigger a re-review.
    update_result = contract.connect(founder).submit_round_update(
        args=[
            "acme-robotics-2",
            "update-2",
            founder.address,
            "METRICS_UPDATE",
            "MRR $90k, 20% MoM growth",
            "Shipped gen-2 arm, signed 2 new pilot customers",
            "ipfs://new-evidence",
            "We addressed the concentration risk with a second supplier",
            "New metrics warrant reconsideration",
        ],
    )
    assert tx_execution_succeeded(update_result)

    rereview_result = contract.connect(founder).start_rereview(
        args=["acme-robotics-2", "update-2"],
    )
    assert tx_execution_succeeded(rereview_result)

    state = json.loads(contract.get_startup(args=["acme-robotics-2"]))
    assert state["rereview_result"] is not None
    _assert_memo_structure(state["rereview_result"])
    assert state["rereview_result"]["rereview_status"] == "REREVIEW_READY"

    update_state = json.loads(contract.get_round_update(args=["update-2"]))
    assert update_state["rereview_status"] == "REREVIEW_READY"
