#!/usr/bin/env python3
from src.pll_trainer.alg_fetcher import fetch_and_save
import os

data_dir = os.path.join(os.path.dirname(__file__), 'data')
if not os.path.exists(data_dir):
    os.makedirs(data_dir)

print('Fetching PLL list...')
pll = fetch_and_save('PLL', os.path.join(data_dir, 'pll.json'))
print(f'Fetched {len(pll)} PLL entries')
print('Fetching OLL list...')
oll = fetch_and_save('OLL', os.path.join(data_dir, 'oll.json'))
print(f'Fetched {len(oll)} OLL entries')
print('Saved to data/pll.json and data/oll.json')
