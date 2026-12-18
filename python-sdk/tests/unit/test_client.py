"""
Tests for RlnClient.
"""

import logging
from unittest.mock import AsyncMock, patch

import pytest

from rln_sdk import (
    AssetBalanceResponse,
    AssetSchema,
    CreateUtxosRequest,
    DecodeRGBInvoiceRequest,
    DecodeRGBInvoiceResponse,
    DecodeSwapstringRequest,
    DecodeSwapstringResponse,
    EmptyResponse,
    LinkRequest,
    LinkResponse,
    ListAssetsRequest,
    MakerExecuteRequest,
    NetworkError,
    ProvideOutOfBandConsignmentRequest,
    RlnClient,
    RlnConfig,
    SyncKeychain1,
    SyncOptions,
    SyncRequest,
    SyncStrategy,
    TimeoutError,
    ValidationError,
    get_sdk_name,
    get_version,
    parse_raw_amount,
    to_display_amount,
)


@pytest.fixture
def rln(node_url: str) -> RlnClient:
    """RlnClient pointed at a node that is never contacted (calls are mocked)."""
    return RlnClient.create(node_url)


class TestRlnClientCreate:
    """Tests for RlnClient construction."""

    def test_create(self, node_url: str) -> None:
        client = RlnClient.create(node_url)
        assert isinstance(client, RlnClient)
        assert client._http._config.node_url == node_url
        assert client._http._config.max_retries == 0

    def test_create_with_options(self, node_url: str) -> None:
        client = RlnClient.create(
            node_url, api_key="token", timeout=5, max_retries=2, log_level=logging.DEBUG
        )
        config = client._http._config
        assert (config.api_key, config.timeout, config.max_retries) == ("token", 5, 2)
        assert client._http._build_headers()["Authorization"] == "Bearer token"

    def test_create_from_config(self, config: RlnConfig) -> None:
        client = RlnClient.from_config(config)
        assert isinstance(client, RlnClient)

    async def test_context_manager_closes(self, node_url: str) -> None:
        client = RlnClient.create(node_url)
        with patch.object(client._http, "close", new_callable=AsyncMock) as close:
            async with client:
                pass
        close.assert_awaited_once()


class TestUtilityFunctions:
    """Tests for utility functions."""

    def test_parse_raw_amount(self) -> None:
        """Test converting to smallest units."""
        # BTC to satoshis
        assert parse_raw_amount(1.0, 8) == 100_000_000
        assert parse_raw_amount(0.5, 8) == 50_000_000
        assert parse_raw_amount(1.5, 8) == 150_000_000
        assert parse_raw_amount(0.00000001, 8) == 1

        # USDT with precision 6
        assert parse_raw_amount(1.0, 6) == 1_000_000
        assert parse_raw_amount(100.50, 6) == 100_500_000

    def test_to_display_amount(self) -> None:
        """Test converting to display units."""
        # Satoshis to BTC
        assert to_display_amount(100_000_000, 8) == 1.0
        assert to_display_amount(50_000_000, 8) == 0.5
        assert to_display_amount(150_000_000, 8) == 1.5
        assert to_display_amount(1, 8) == 0.00000001

        # USDT smallest units to display
        assert to_display_amount(1_000_000, 6) == 1.0
        assert to_display_amount(100_500_000, 6) == 100.5

    def test_parse_raw_amount_rejects_extra_precision(self) -> None:
        """Public helper must reject values that would otherwise be rounded."""
        with pytest.raises(ValidationError, match="more than 8 decimal places"):
            parse_raw_amount(1.234567891, 8)

    def test_conversion_roundtrip(self) -> None:
        """Test that conversion roundtrips correctly."""
        original = 1.23456789
        precision = 8
        smallest = parse_raw_amount(original, precision)
        display = to_display_amount(smallest, precision)
        # Note: floating point precision limits
        assert abs(display - 1.23456789) < 1e-8

    def test_get_version(self) -> None:
        """Test get_version returns a string."""
        version = get_version()
        assert isinstance(version, str)
        assert len(version) > 0
        # Check version format (semver-like)
        parts = version.split(".")
        assert len(parts) >= 2

    def test_get_sdk_name(self) -> None:
        """Test get_sdk_name returns expected name."""
        name = get_sdk_name()
        assert name == "rln-sdk"


# =============================================================================
# Bug-fix regression tests
# =============================================================================


class TestCreateUtxosFeeRate:
    """create_utxos must serialize the current generated request shape."""

    async def test_fee_rate_sent_as_int(self, rln: RlnClient) -> None:
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = {}
            await rln.create_utxos(
                CreateUtxosRequest(up_to=True, num=5, fee_rate=1, skip_sync=False)
            )

            sent = mock.call_args[0][1]
            assert isinstance(sent, dict)
            assert isinstance(sent["fee_rate"], int)
            assert sent["fee_rate"] == 1

    async def test_fee_rate_none_omitted(self, rln: RlnClient) -> None:
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = {}
            await rln.create_utxos(
                CreateUtxosRequest(up_to=True, num=5, fee_rate=1, skip_sync=False)
            )

            sent = mock.call_args[0][1]
            assert "size" not in sent
            assert sent["fee_rate"] == 1
            assert sent["skip_sync"] is False

    async def test_fee_rate_whole_number(self, rln: RlnClient) -> None:
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = {}
            await rln.create_utxos(CreateUtxosRequest(up_to=False, fee_rate=4, skip_sync=False))

            sent = mock.call_args[0][1]
            assert sent["fee_rate"] == 4
            assert isinstance(sent["fee_rate"], int)


class TestDecodeRgbInvoiceType:
    """decode_rgb_invoice must return DecodeRGBInvoiceResponse."""

    async def test_returns_correct_type(self, rln: RlnClient) -> None:
        fake = {
            "recipient_id": "utxob:abc",
            "recipient_type": "Witness",
            "asset_id": "rgb:2dk...",
            "assignment": {"type": "Any"},
            "network": "Regtest",
            "expiration_timestamp": 1700000000,
            "transport_endpoints": ["rpc://proxy.example.com/json-rpc"],
            "unknown_query_params": {},
            "encryption": "Optional",
        }
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = fake
            result = await rln.decode_rgb_invoice(DecodeRGBInvoiceRequest(invoice="rgb:..."))

        assert isinstance(result, DecodeRGBInvoiceResponse)
        assert result.recipient_id == "utxob:abc"
        assert result.transport_endpoints == ["rpc://proxy.example.com/json-rpc"]

    def test_decode_response_has_no_invoice_field(self) -> None:
        assert "invoice" not in DecodeRGBInvoiceResponse.model_fields


class TestDecodeSwapstring:
    """decode_swapstring must send the generated request and parse its response."""

    async def test_decodes_string_input(self, rln: RlnClient) -> None:
        fake = {
            "qty_from": 30,
            "qty_to": 10,
            "from_asset": None,
            "to_asset": "rgb:asset",
            "expiry": 1715896416,
            "payment_hash": "a" * 64,
        }

        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = fake
            result = await rln.decode_swapstring("30///10/rgb:asset/1715896416/hash")

        path, sent = mock.call_args[0]
        assert path == "/decodeswapstring"
        assert isinstance(sent, DecodeSwapstringRequest)
        assert sent.swapstring == "30///10/rgb:asset/1715896416/hash"
        assert isinstance(result, DecodeSwapstringResponse)
        assert result.qty_from == 30
        assert result.from_asset is None
        assert result.to_asset == "rgb:asset"
        assert result.payment_hash == "a" * 64


class TestMakerExecuteType:
    """maker_execute must return EmptyResponse."""

    async def test_returns_empty_response(self, rln: RlnClient) -> None:
        fake = {}
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = fake
            result = await rln.maker_execute(
                MakerExecuteRequest(swapstring="s", payment_secret="p", taker_pubkey="t")
            )

        assert isinstance(result, EmptyResponse)

    def test_type_exported_from_package(self) -> None:
        from rln_sdk import EmptyResponse as Exported

        assert Exported is EmptyResponse


class TestSyncRgbWalletRequest:
    """sync_rgb_wallet must send the regenerated /sync request body."""

    async def test_sends_default_sync_request(self, rln: RlnClient) -> None:
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = {}
            await rln.sync_rgb_wallet()

            path, sent = mock.call_args[0]
            assert path == "/sync"
            assert isinstance(sent, SyncRequest)
            assert sent.model_dump(mode="json") == {
                "options": {"keychain": "Colored", "strategy": "FastSync"}
            }

    async def test_accepts_explicit_sync_request(self, rln: RlnClient) -> None:
        request = SyncRequest(
            options=SyncOptions(
                keychain=SyncKeychain1(Vanilla={"lookback": 20}),
                strategy=SyncStrategy.FULL_SCAN,
            )
        )

        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = {}
            await rln.sync_rgb_wallet(request)

            assert mock.call_args[0] == ("/sync", request)


class TestListAssetsEnumSerialization:
    """filter_asset_schemas enums must serialize to string values."""

    def test_json_mode_serializes_enums(self) -> None:
        req = ListAssetsRequest(filter_asset_schemas=[AssetSchema.NIA, AssetSchema.UDA])
        dumped = req.model_dump(mode="json", exclude_none=True)
        for v in dumped["filter_asset_schemas"]:
            assert isinstance(v, str), f"Expected str, got {type(v)}"

    def test_python_mode_keeps_enum_objects(self) -> None:
        """Confirm mode='python' (old default) keeps Enum objects -- the original bug."""
        req = ListAssetsRequest(filter_asset_schemas=[AssetSchema.NIA])
        dumped = req.model_dump(exclude_none=True)
        assert isinstance(dumped["filter_asset_schemas"][0], AssetSchema)

    async def test_node_post_serializes_enums(self, rln: RlnClient) -> None:
        """HttpClient.node_post must produce JSON-safe dicts for enum fields."""
        http = rln._http
        body = ListAssetsRequest(filter_asset_schemas=[AssetSchema.NIA])

        with patch.object(http, "_request", new_callable=AsyncMock) as mock:
            mock.return_value = {"nia": [], "uda": [], "cfa": []}
            await http.node_post("/listassets", body)

            json_payload = mock.call_args[1]["json"]
            assert json_payload["filter_asset_schemas"] == ["Nia"]


class TestListAssetsIfaParsing:
    """IFA assets must survive list_assets response normalization."""

    async def test_list_assets_preserves_ifa_entries(self, rln: RlnClient) -> None:
        fake = {
            "nia": [],
            "uda": [],
            "cfa": [],
            "ifa": [
                {
                    "asset_id": "rgb1ifaassetid",
                    "ticker": "IFA",
                    "name": "IFA Asset",
                    "details": None,
                    "precision": 0,
                    "initial_supply": 1,
                    "max_supply": 1,
                    "known_circulating_supply": 1,
                    "timestamp": 1700000000,
                    "added_at": 1700000001,
                    "balance": {
                        "settled": 1,
                        "future": 0,
                        "spendable": 1,
                        "offchain_outbound": 0,
                        "offchain_inbound": 0,
                    },
                    "media": None,
                }
            ],
        }

        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = fake
            result = await rln.list_assets()

        assert len(result.ifa) == 1
        assert isinstance(result.ifa[0].balance, AssetBalanceResponse)
        assert result.ifa[0].__class__.__name__ == "AssetIFA"
        assert result.ifa[0].ticker == "IFA"


class TestConnectionErrorHandling:
    """Connection errors should be wrapped in NetworkError with clear messages."""

    async def test_connection_error_wrapped(self) -> None:
        """httpx.ConnectError should be wrapped in NetworkError."""

        client = RlnClient.create("http://invalid.nonexistent.domain")
        with pytest.raises(NetworkError) as exc_info:
            await client.get_node_info()

        assert "Network error" in str(exc_info.value) or "Failed to connect" in str(exc_info.value)
        assert exc_info.value.code == "NETWORK_ERROR"

    async def test_dns_error_user_friendly(self) -> None:
        """DNS resolution failure should give user-friendly error."""
        client = RlnClient.create("http://does-not-exist.local")
        with pytest.raises(NetworkError) as exc_info:
            await client.get_node_info()

        error_msg = str(exc_info.value)
        assert "Failed to connect" in error_msg or "Network error" in error_msg


class TestUnlockWalletTimeoutHandling:
    """unlock_wallet should surface a clear hint on timeout."""

    async def test_unlock_timeout_contains_resync_hint(self, rln: RlnClient) -> None:
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.side_effect = TimeoutError("Request timed out")

            with pytest.raises(TimeoutError, match="it may still be syncing"):
                await rln.unlock_wallet({"password": "secret"})


class TestListAssetsBfaParsing:
    """BFA assets must survive list_assets response normalization."""

    async def test_list_assets_keeps_bfa_entries(self, rln: RlnClient) -> None:
        fake = {
            "nia": [],
            "bfa": [
                {
                    "asset_id": "rgb:bfa",
                    "ticker": None,
                    "name": "USDT",
                    "details": None,
                    "precision": 6,
                    "known_circulating_supply": 100,
                    "timestamp": 1700000000,
                    "added_at": 1700000001,
                    "balance": {
                        "settled": 100,
                        "future": 100,
                        "spendable": 100,
                        "offchain_outbound": 0,
                        "offchain_inbound": 0,
                    },
                    "media": None,
                }
            ],
        }
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = fake
            result = await rln.list_assets([AssetSchema.BFA])

        assert result.bfa is not None and len(result.bfa) == 1
        assert result.bfa[0].ticker is None
        assert result.bfa[0].balance.spendable == 100


class TestNewEndpoints:
    """Endpoints added for RLN 0.11."""

    async def test_link(self, rln: RlnClient) -> None:
        with patch.object(rln._http, "node_post", new_callable=AsyncMock) as mock:
            mock.return_value = {"txid": "ab" * 32}
            result = await rln.link(
                LinkRequest(
                    asset_id="rgb:a", linked_to_contract="rgb:b", fee_rate=2, min_confirmations=1
                )
            )
        assert mock.call_args[0][0] == "/link"
        assert isinstance(result, LinkResponse)
        assert result.txid == "ab" * 32

    async def test_provide_out_of_band_consignment_is_multipart(self, rln: RlnClient) -> None:
        with patch.object(rln._http, "node_post_multipart", new_callable=AsyncMock) as mock:
            mock.return_value = {"transfers": {}}
            await rln.provide_out_of_band_consignment(
                ProvideOutOfBandConsignmentRequest(file=b"consignment", media=[b"m0", b"m1"])
            )
        path = mock.call_args[0][0]
        files = mock.call_args[1]["files"]
        assert path == "/provideoutofbandconsignment"
        assert [name for name, _ in files] == ["file", "media", "media"]
        assert files[0][1][1] == b"consignment"
