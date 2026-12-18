"""Print the state of an RGB Lightning Node.

Usage: RLN_NODE_URL=http://localhost:3001 python examples/node_info.py
"""

import asyncio
import os

from rln_sdk import AssetSchema, RlnClient, RlnError


async def main() -> None:
    node_url = os.environ.get("RLN_NODE_URL", "http://localhost:3001")
    async with RlnClient.create(node_url, api_key=os.environ.get("RLN_API_KEY")) as node:
        try:
            info = await node.get_node_info()
        except RlnError as e:
            print(f"Node not ready: {e} ({e.code})")
            return
        print(f"pubkey: {info.pubkey}")
        print(f"channels: {info.num_channels}, peers: {info.num_peers}")

        balance = await node.get_btc_balance(skip_sync=True)
        print(f"vanilla: {balance.vanilla.spendable} sat, colored: {balance.colored.spendable} sat")

        assets = await node.list_assets([AssetSchema.NIA, AssetSchema.BFA])
        for nia in assets.nia or []:
            print(f"NIA {nia.ticker} {nia.asset_id}: {nia.balance.spendable}")
        for bfa in assets.bfa or []:
            print(f"BFA {bfa.ticker or '-'} {bfa.asset_id}: {bfa.balance.spendable}")


if __name__ == "__main__":
    asyncio.run(main())
