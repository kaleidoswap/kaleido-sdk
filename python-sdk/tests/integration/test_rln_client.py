"""
Tests for RlnClient.
"""

import pytest

from rln_sdk import (
    AssetBalanceRequest,
    AssetFilterId,
    AssetMetadataRequest,
    AssetSchema,
    ChangePasswordRequest,
    CheckIndexerUrlRequest,
    ConnectPeerRequest,
    CreateUtxosRequest,
    DecodeLNInvoiceRequest,
    DecodeRGBInvoiceRequest,
    DecodeRGBInvoiceResponse,
    DisconnectPeerRequest,
    EstimateFeeRequest,
    FailTransfersRequest,
    GetChannelIdRequest,
    GetPaymentRequest,
    GetSwapRequest,
    InvoiceStatusRequest,
    ListTransactionsRequest,
    ListTransfersRequest,
    ListUnspentsRequest,
    LNInvoiceRequest,
    RefreshRequest,
    RevokeTokenRequest,
    RgbInvoiceRequest,
    RlnClient,
    SignMessageRequest,
)


class TestRlnClientIntegration:
    """Integration tests for RlnClient (requires running node)."""

    # -------------------------------------------------------------------------
    # Wallet & Node Info
    # -------------------------------------------------------------------------

    @pytest.mark.integration
    async def test_get_node_info(self, node: RlnClient) -> None:
        """Test getting node info from running node."""
        info = await node.get_node_info()
        assert info is not None
        assert hasattr(info, "pubkey")

    @pytest.mark.integration
    async def test_get_network_info(self, node: RlnClient) -> None:
        """Test getting network info from running node."""
        info = await node.get_network_info()
        assert info is not None
        assert hasattr(info, "network")

    @pytest.mark.integration
    @pytest.mark.skip(reason="lock_wallet affects subsequent tests (wallet stays locked)")
    async def test_lock_wallet(self, node: RlnClient) -> None:
        """Test locking the wallet (no-op if already locked)."""
        await node.lock_wallet()

    @pytest.mark.integration
    @pytest.mark.skip(reason="change password cannot happen while the node is unlocked")
    async def test_change_password(self, node: RlnClient) -> None:
        """Test change password endpoint (requires valid old/new password)."""
        body = ChangePasswordRequest(old_password="old", new_password="new")
        await node.change_password(body)

    @pytest.mark.integration
    @pytest.mark.skip(
        reason="To change the indexer URL we need another valid indexer URL in the network the node has been initialized with"
    )
    async def test_check_indexer_url(self, node: RlnClient) -> None:
        """Test checking indexer URL validity."""
        body = CheckIndexerUrlRequest(indexer_url="")
        await node.check_indexer_url(body)

    @pytest.mark.integration
    @pytest.mark.skip(reason="The node has not been initialized with any tokens")
    async def test_revoke_token(self, node: RlnClient) -> None:
        """Test revoking a token."""
        body = RevokeTokenRequest(token="")
        await node.revoke_token(body)

    # -------------------------------------------------------------------------
    # BTC Operations
    # -------------------------------------------------------------------------

    @pytest.mark.integration
    async def test_get_address(self, node: RlnClient) -> None:
        """Test getting a Bitcoin address."""
        resp = await node.get_address()
        assert resp is not None
        assert hasattr(resp, "address")

    @pytest.mark.integration
    async def test_get_btc_balance(self, node: RlnClient) -> None:
        """Test getting BTC balance."""
        resp = await node.get_btc_balance(skip_sync=False)
        assert resp is not None
        assert hasattr(resp, "vanilla") or hasattr(resp, "colored")

    @pytest.mark.integration
    async def test_list_transactions(self, node: RlnClient) -> None:
        """Test listing on-chain transactions."""
        body = ListTransactionsRequest(skip_sync=False)
        resp = await node.list_transactions(body)
        assert resp is not None
        assert hasattr(resp, "transactions")

    @pytest.mark.integration
    async def test_list_unspents(self, node: RlnClient) -> None:
        """Test listing unspent outputs."""
        body = ListUnspentsRequest(skip_sync=True)
        resp = await node.list_unspents(body)
        assert resp is not None
        assert hasattr(resp, "unspents")

    @pytest.mark.integration
    @pytest.mark.skip(reason="Node may return 403 Cannot estimate fees when indexer unavailable")
    async def test_estimate_fee(self, node: RlnClient) -> None:
        """Test estimating on-chain fee."""
        body = EstimateFeeRequest(blocks=1)
        resp = await node.estimate_fee(body)
        assert resp is not None
        assert hasattr(resp, "fee_rate")

    # -------------------------------------------------------------------------
    # RGB Asset Operations
    # -------------------------------------------------------------------------

    @pytest.mark.integration
    async def test_list_assets(self, node: RlnClient) -> None:
        """Test listing RGB assets."""
        resp = await node.list_assets()
        assert resp is not None
        assert hasattr(resp, "nia") or hasattr(resp, "cfa") or hasattr(resp, "uda")

    @pytest.mark.integration
    async def test_list_assets_with_filter(self, node: RlnClient) -> None:
        """Test listing assets with enum filter (regression: enum serialization)."""
        resp = await node.list_assets(filter_asset_schemas=[AssetSchema.NIA])
        assert resp is not None
        assert hasattr(resp, "nia")

    @pytest.mark.integration
    async def test_create_utxos(self, node: RlnClient) -> None:
        """Test creating UTXOs with fee_rate (regression: fee_rate int cast)."""
        body = CreateUtxosRequest(up_to=True, num=5, fee_rate=1, skip_sync=True)
        await node.create_utxos(body)

    @pytest.mark.integration
    async def test_get_asset_balance(self, node: RlnClient) -> None:
        """Test getting asset balance (requires valid asset_id)."""
        # First we need to extract an asset_id from the list of assets
        assets = await node.list_assets()
        asset_id = assets.nia[0].asset_id
        body = AssetBalanceRequest(asset_id=asset_id)
        resp = await node.get_asset_balance(body)
        assert resp is not None
        assert hasattr(resp, "settled") or hasattr(resp, "spendable")

    @pytest.mark.integration
    async def test_get_asset_metadata(self, node: RlnClient) -> None:
        """Test getting asset metadata (requires valid asset_id)."""
        # First we need to extract an asset_id from the list of assets
        assets = await node.list_assets()
        asset_id = assets.nia[0].asset_id
        body = AssetMetadataRequest(asset_id=asset_id)
        resp = await node.get_asset_metadata(body)
        assert resp is not None

    @pytest.mark.integration
    async def test_list_transfers(self, node: RlnClient) -> None:
        """Test listing RGB transfers."""
        # First we need to extract an asset_id from the list of assets
        assets = await node.list_assets()
        asset_id = assets.nia[0].asset_id
        body = ListTransfersRequest(asset_filter=AssetFilterId(type="Id", value=asset_id))
        resp = await node.list_transfers(body)
        assert resp is not None
        assert hasattr(resp, "transfers")

    @pytest.mark.integration
    async def test_refresh_transfers(self, node: RlnClient) -> None:
        """Test refreshing pending RGB transfers."""
        body = RefreshRequest(skip_sync=False)
        await node.refresh_transfers(body)

    @pytest.mark.integration
    async def test_sync_rgb_wallet(self, node: RlnClient) -> None:
        """Test syncing the RGB wallet (POST /sync)."""
        await node.sync_rgb_wallet()

    @pytest.mark.integration
    @pytest.mark.skip(reason="Requires valid digest from an asset with media")
    async def test_get_asset_media(self, node: RlnClient) -> None:
        """Test getting asset media (POST /getassetmedia)."""
        from rln_sdk import GetAssetMediaRequest

        body = GetAssetMediaRequest(digest="")
        resp = await node.get_asset_media(body)
        assert resp is not None

    @pytest.mark.integration
    @pytest.mark.skip(reason="No pending transfers to fail")
    async def test_fail_transfers(self, node: RlnClient) -> None:
        """Test failing pending RGB transfers (no-op if none pending)."""
        body = FailTransfersRequest()
        resp = await node.fail_transfers(body)
        assert resp is not None

    # -------------------------------------------------------------------------
    # Lightning Channels
    # -------------------------------------------------------------------------

    @pytest.mark.integration
    async def test_list_channels(self, node: RlnClient) -> None:
        """Test listing channels from running node."""
        channels = await node.list_channels()
        assert channels is not None
        assert hasattr(channels, "channels")

    @pytest.mark.integration
    @pytest.mark.skip(reason="No temporary channel ID to get")
    async def test_get_channel_id(self, node: RlnClient) -> None:
        """Test getting channel ID from temporary channel ID."""
        body = GetChannelIdRequest(temporary_channel_id="")
        resp = await node.get_channel_id(body)
        assert resp is not None
        assert hasattr(resp, "channel_id")

    # -------------------------------------------------------------------------
    # Lightning Peers
    # -------------------------------------------------------------------------

    @pytest.mark.integration
    async def test_list_peers(self, node: RlnClient) -> None:
        """Test listing peers from running node."""
        peers = await node.list_peers()
        assert peers is not None
        assert hasattr(peers, "peers")

    @pytest.mark.integration
    @pytest.mark.skip(reason="No peer pubkey and address to connect to")
    async def test_connect_peer(self, node: RlnClient) -> None:
        """Test connect peer endpoint (requires valid peer_pubkey_and_addr)."""
        body = ConnectPeerRequest(peer_pubkey_and_addr="")
        await node.connect_peer(body)

    @pytest.mark.integration
    @pytest.mark.skip(reason="No peer pubkey to disconnect from")
    async def test_disconnect_peer(self, node: RlnClient) -> None:
        """Test disconnect peer endpoint (requires valid peer_pubkey)."""
        body = DisconnectPeerRequest(
            peer_pubkey="",
        )
        await node.disconnect_peer(body)

    # -------------------------------------------------------------------------
    # Invoices & Payments
    # -------------------------------------------------------------------------

    @pytest.mark.integration
    async def test_decode_ln_invoice_str(self, node: RlnClient, second_node: RlnClient) -> None:
        """Test decoding LN invoice (string overload)."""
        body = LNInvoiceRequest(amt_msat=1000, expiry_sec=3600)
        resp = await second_node.create_ln_invoice(body)
        assert resp is not None
        assert hasattr(resp, "invoice")
        body = resp.invoice
        resp = await node.decode_ln_invoice(body)
        assert resp is not None

    @pytest.mark.integration
    async def test_decode_ln_invoice_request(self, node: RlnClient, second_node: RlnClient) -> None:
        """Test decoding LN invoice (request body)."""
        body = LNInvoiceRequest(amt_msat=1000, expiry_sec=3600)
        resp = await second_node.create_ln_invoice(body)
        assert resp is not None
        assert hasattr(resp, "invoice")
        body = DecodeLNInvoiceRequest(invoice=resp.invoice)
        resp = await node.decode_ln_invoice(body)
        assert resp is not None

    @pytest.mark.integration
    async def test_decode_rgb_invoice(self, node: RlnClient, second_node: RlnClient) -> None:
        """Test decoding RGB invoice returns DecodeRGBInvoiceResponse."""
        create_body = RgbInvoiceRequest(min_confirmations=1, witness=False)
        create_resp = await second_node.create_rgb_invoice(create_body)
        assert create_resp is not None
        assert hasattr(create_resp, "invoice")
        decode_body = DecodeRGBInvoiceRequest(invoice=create_resp.invoice)
        decoded = await node.decode_rgb_invoice(decode_body)
        assert decoded is not None
        assert isinstance(decoded, DecodeRGBInvoiceResponse)
        assert hasattr(decoded, "recipient_id")
        assert hasattr(decoded, "recipient_type")

    @pytest.mark.integration
    async def test_get_invoice_status(self, node: RlnClient) -> None:
        """Test getting invoice status (query the same node that created the invoice)."""
        create_req = LNInvoiceRequest(amt_msat=1000, expiry_sec=3600)
        invoice_resp = await node.create_ln_invoice(create_req)
        assert invoice_resp is not None
        assert hasattr(invoice_resp, "invoice")
        assert invoice_resp.invoice
        status_resp = await node.get_invoice_status(
            InvoiceStatusRequest(invoice=invoice_resp.invoice)
        )
        assert status_resp is not None
        assert hasattr(status_resp, "status")

    @pytest.mark.integration
    async def test_list_payments(self, node: RlnClient) -> None:
        """Test listing Lightning payments."""
        resp = await node.list_payments()
        assert resp is not None
        assert hasattr(resp, "payments")

    @pytest.mark.integration
    @pytest.mark.skip(reason="Requires existing payment hash; node returns 403 when not found")
    async def test_get_payment(self, node: RlnClient) -> None:
        """Test getting payment by hash."""
        body = GetPaymentRequest(payment_hash="0" * 64)
        resp = await node.get_payment(body)
        assert resp is not None

    # -------------------------------------------------------------------------
    # Maker/Taker Swaps
    # -------------------------------------------------------------------------

    @pytest.mark.integration
    async def test_get_taker_pubkey(self, node: RlnClient) -> None:
        """Test getting taker public key."""
        pubkey = await node.get_taker_pubkey()
        assert isinstance(pubkey, str)

    @pytest.mark.integration
    async def test_list_swaps(self, node: RlnClient) -> None:
        """Test listing swaps."""
        resp = await node.list_swaps()
        assert resp is not None
        assert hasattr(resp, "maker") or hasattr(resp, "taker")

    @pytest.mark.integration
    @pytest.mark.skip(reason="No swap payment hash to get")
    async def test_get_swap(self, node: RlnClient) -> None:
        """Test getting swap by payment hash."""
        body = GetSwapRequest(payment_hash="", taker=False)
        resp = await node.get_swap(body)
        assert resp is not None

    # -------------------------------------------------------------------------
    # Utility
    # -------------------------------------------------------------------------

    @pytest.mark.integration
    async def test_sign_message(self, node: RlnClient) -> None:
        """Test signing a message."""
        body = SignMessageRequest(message="test")
        resp = await node.sign_message(body)
        assert resp is not None
        assert hasattr(resp, "signed_message")
