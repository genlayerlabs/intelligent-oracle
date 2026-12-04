---
name: deploy
description: Deploy GenLayer intelligent contracts using the deployment script. User-invoked only.
disable-model-invocation: true
---

Deploy contracts using the scripts module. Accepts optional arguments via $ARGUMENTS.

```bash
cd scripts && npm run deploy $ARGUMENTS
```

Before deploying:
1. Confirm `NETWORK` (studionet, localnet, testnetBradbury, testnetClarke) in scripts/.env
2. Run `npm run load-check` first: it runs every constructor on that network's GenVM without a transaction
3. Confirm the user intends to deploy (this modifies on-chain state)

After deployment, report the contract address(es) returned.
