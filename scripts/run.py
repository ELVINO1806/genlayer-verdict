import sys, os, json, time
sys.path.insert(0, os.path.expanduser('~/workspace/genlayer-agent/pylibs'))
import requests
from genlayer_py import create_client, create_account
from genlayer_py.chains import studionet

HOME = os.path.expanduser('~')
ROOT = os.path.expanduser('~/workspace/genlayer-verdict')
RPC = 'https://studio.genlayer.com/api'
STATE = os.path.join(ROOT, 'deployment.json')
wallet = json.load(open(os.path.join(HOME, '.genlayer', 'wallet.json')))
ADDRESS = wallet['address']

def log(obj):
    print(json.dumps(obj, default=str), flush=True)

def rpc(method, params):
    r = requests.post(RPC, json={'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}, timeout=120)
    return r.json()

def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {}

def save_state(s):
    json.dump(s, open(STATE, 'w'), indent=2)

def fees_from(est):
    fees = {'distribution': est.get('distribution'), 'feeValue': est.get('feeValue') or est.get('fee_value')}
    ma = est.get('messageAllocations') or est.get('message_allocations')
    if ma:
        fees['messageAllocations'] = ma
    return fees

def retry(fn, label, tries=5, wait=12):
    last = None
    for i in range(tries):
        try:
            return fn()
        except Exception as e:
            last = e
            log({'step': label + '_retry', 'try': i + 1, 'err': str(e)[:300]})
            time.sleep(wait)
    raise last

bal = rpc('eth_getBalance', [ADDRESS, 'latest']).get('result', '0x0')
log({'step': 'balance_61999_wei', 'wei': int(bal, 16)})
if int(bal, 16) < 10**18:
    res = rpc('sim_fundAccount', [ADDRESS, '100000000000000000000'])
    log({'step': 'funded', 'result': str(res)[:200]})
    time.sleep(5)

account = create_account(wallet['privateKey'])
client = create_client(chain=studionet, account=account)
retry(lambda: log({'step': 'nonce', 'nonce': client.get_current_nonce(address=ADDRESS)}), 'nonce')

cmd = sys.argv[1] if len(sys.argv) > 1 else 'deploy'
state = load_state()

if cmd == 'deploy':
    code = open(os.path.join(ROOT, 'contracts', 'verdict.py')).read()
    est = retry(lambda: client.estimate_transaction_fees(), 'estimate_deploy')
    fees = fees_from(est)
    log({'step': 'deploy_fees', 'fee_value': fees['feeValue']})
    tx = retry(lambda: client.deploy_contract(code=code, args=[], fees=fees), 'deploy')
    if isinstance(tx, bytes):
        tx = '0x' + tx.hex()
    log({'step': 'deploy_tx', 'tx': str(tx)})
    state['deploy_tx'] = str(tx)
    save_state(state)
    receipt = retry(lambda: client.wait_for_transaction_receipt(transaction_hash=str(tx), wait_until='decided', interval=10, retries=60), 'wait_deploy', tries=3, wait=15)
    log({'step': 'deploy_receipt', 'receipt': str(receipt)[:1200]})
    # find contract address from tx data
    txd = retry(lambda: client.get_transaction(transaction_hash=str(tx)), 'get_tx')
    log({'step': 'deploy_tx_data', 'data': str(txd)[:1500]})
    for attr in ('contract_address', 'recipient', 'to_address', 'to'):
        val = getattr(txd, attr, None)
        if val:
            state['contract'] = str(val)
            break
    if isinstance(txd, dict):
        for k in ('contract_address', 'recipient', 'to_address', 'to'):
            if txd.get(k):
                state['contract'] = str(txd[k])
                break
    save_state(state)
    log({'step': 'state', 'state': state})

elif cmd == 'claim':
    contract = state['contract']
    claim = sys.argv[2]
    url = sys.argv[3]
    args = [claim, url]
    try:
        est = client.estimate_transaction_fees_for_write(address=contract, function_name='submit_claim', args=args)
    except Exception as e:
        log({'step': 'estimate_for_write_failed_fallback_generic', 'err': str(e)[:300]})
        est = retry(lambda: client.estimate_transaction_fees(), 'estimate_claim_generic')
    fees = fees_from(est)
    log({'step': 'claim_fees', 'fee_value': fees['feeValue']})
    tx = retry(lambda: client.write_contract(address=contract, function_name='submit_claim', args=args, value=0, fees=fees), 'write_claim')
    if isinstance(tx, bytes):
        tx = '0x' + tx.hex()
    log({'step': 'claim_tx', 'tx': str(tx)})
    state.setdefault('claim_txs', []).append(str(tx))
    save_state(state)
    receipt = retry(lambda: client.wait_for_transaction_receipt(transaction_hash=str(tx), wait_until='decided', interval=10, retries=90), 'wait_claim', tries=3, wait=15)
    log({'step': 'claim_receipt', 'receipt': str(receipt)[:1200]})

elif cmd == 'read':
    contract = state['contract']
    cnt = retry(lambda: client.read_contract(address=contract, function_name='count', args=[]), 'read_count')
    log({'step': 'count', 'count': str(cnt)})
    recent = retry(lambda: client.read_contract(address=contract, function_name='get_recent', args=[10]), 'read_recent')
    log({'step': 'recent', 'recent': str(recent)[:2000]})
    state['count'] = str(cnt)
    state['recent'] = str(recent)
    save_state(state)

log({'step': 'DONE', 'cmd': cmd})
