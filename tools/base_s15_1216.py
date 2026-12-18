"""The dashboard's s15_* tables as they were live on 16 December (version 2, before the grok rows), rebuilt byte for
byte from their values and checked by sha256. They are the input of merge_s15_1216.py.

Usage: python tools/base_s15_1216.py [dir]   (default scriptoutputs/bakeoff_page_1216; writes dir/s15_base/*.json)
Exit status 1 if any table does not match its recorded hash.
"""
import hashlib, json, os, sys
WT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WT, "scriptoutputs", "bakeoff_page_1216")
OUT = os.path.join(DIR, "s15_base")
os.makedirs(OUT, exist_ok=True)
N = None
C = {"haiku": "Haiku 5.5", "haiku-thinking": "Haiku 5.5 + thinking", "haiku-thinking-high": "Haiku 5.5 + thinking, high effort",
     "local-qwen4-35b": "Qwen4 35B-A3B", "local-qwen4-35b-thinking": "Qwen4 35B-A3B + thinking",
     "local-qwen35-9b": "Qwen 3.5 9B", "grok-4.20": "grok-4.20"}

def rows(fields, data):
    return [dict(zip(fields, r)) for r in data]

T = {}
mf = ["key", "contestant", "seeds", "mean", "best", "worst", "beat_rules", "beat_reference", "shared_seeds"]
for s in range(2001, 2011):
    mf += [f"s{s}", f"d{s}"]
T["s15_matrix"] = ("3aa05a81f294b3b645ebdd71910599b26039a76b0def7899c64dd516e4a3c6ed", rows(mf, [
 ["haiku", C["haiku"], 5, -33.5, 5.5, -57.9, 1, 0, 5, -31.4, -98.4, -57.9, -121.7, -33.8, -88.2, 5.5, -57.6, -49.7, -101.6] + [N] * 10,
 ["haiku-thinking", C["haiku-thinking"], 5, 60.0, 67.0, 51.9, 5, N, N, 67.0, N, 63.8, N, 54.4, N, 63.1, N, 51.9, N] + [N] * 10,
 ["haiku-thinking-high", C["haiku-thinking-high"], 5, 55.9, 65.3, 42.6, 5, 2, 5, 63.2, -3.8, 65.3, 1.6, 60.8, 6.4, 47.4, -15.8, 42.6, -9.2] + [N] * 10,
 ["local-qwen4-35b", C["local-qwen4-35b"], 5, 34.0, 64.8, -5.2, 4, 0, 5, 64.8, -2.2, 44.2, -19.5, -5.2, -59.6, 35.7, -27.4, 30.2, -21.7] + [N] * 10,
 ["local-qwen4-35b-thinking", C["local-qwen4-35b-thinking"], 3, 47.2, 63.4, 35.9, 3, 0, 3, 42.3, -24.7, 63.4, -0.4, 35.9, -18.6] + [N] * 14,
 ["local-qwen35-9b", C["local-qwen35-9b"], 5, 5.1, 36.8, -21.7, 4, 0, 5, 36.8, -30.2, 6.6, -57.2, 0.6, -53.8, 3.5, -59.7, -21.7, -73.6] + [N] * 10,
 ["grok-4.20", C["grok-4.20"], 10, 10.5, 44.0, -31.2, 8, 0, 5, 44.0, -23.0, 22.6, -41.1, 8.4, -46.0, 18.5, -44.6, -27.2, -79.1,
  27.4, N, 20.2, N, -31.2, N, 12.6, N, 10.0, N],
]))

ef = ["key", "contestant", "runs", "cost_usd", "cost_per_run_usd", "cost_100_turns_usd", "cost_per_decision_usd", "minutes_per_run",
      "hours_100_turns", "call_minutes_per_run", "calls_per_run", "decisions_per_run", "repairs_per_run", "reflects_per_run",
      "repair_share_pct", "tokens_in_call", "tokens_out_call", "tokens_out_run", "tokens_in_run", "cached_pct", "p50_s", "p95_s",
      "max_s", "thinking_share_pct", "prompt_chars_call", "memory_share_pct", "read_tok_s", "write_tok_s", "slowest_write_tok_s",
      "budget_stops", "ceiling_usd", "worth_mean", "worth_per_hour", "usd_per_point", "input_cost_share_pct"]
eco = rows(ef, [
 ["haiku", C["haiku"], 5, 0.241, 0.048, 0.16, 0.0011, 2.1, 0.1, 1.8, 54.8, 44.0, 1.8, 9.0, 3.3, 7493, 263, 14435, 410604, 0.0, 1.9, 2.8, 3.4, 0.0, 18525, 13.7, N, N, N, 0, 0.25, -33.5, N, N, 85.1],
 ["haiku-thinking", C["haiku-thinking"], 5, 0.485, 0.097, 0.32, 0.0021, 9.4, 0.5, 9.2, 56.8, 46.8, 1.0, 9.0, 1.8, 7563, 1901, 107981, 429594, 0.0, 9.4, 15.7, 19.0, 72.2, 18639, 13.5, N, N, N, 0, 0.36, 60.0, 383.0, 0.0016, 44.3],
 ["haiku-thinking-high", C["haiku-thinking-high"], 5, 0.825, 0.165, 0.55, 0.0034, 18.9, 1.0, 18.6, 60.0, 49.2, 1.8, 9.0, 3.0, 7933, 3912, 234725, 475986, 0.0, 17.6, 33.3, 49.1, 84.2, 19478, 13.9, N, N, N, 0, 0.36, 55.9, 177.5, 0.003, 28.9],
 ["local-qwen4-35b", C["local-qwen4-35b"], 5, 0, 0.0, 0.0, 0.0, 22.8, 1.3, 22.5, 74.4, 57.4, 8.0, 9.0, 10.8, 6588, 401, 29827, 490180, 26.4, 17.7, 29.4, 50.3, 0.0, 21263, 14.5, 1061.9, 29.7, 24.1, 0, 0.25, 34.0, 89.5, N, N],
 ["local-qwen4-35b-thinking", C["local-qwen4-35b-thinking"], 3, 0, 0.0, 0.0, 0.0, 107.8, 6.0, 107.6, 68.3, 52.0, 7.3, 9.0, 10.7, 6436, 3116, 212947, 439773, 9.4, 101.2, 123.1, 133.8, 88.0, 20794, 13.9, 939.5, 35.6, 29.6, 0, 0.25, 47.2, 26.3, N, N],
 ["local-qwen35-9b", C["local-qwen35-9b"], 5, 0, 0.0, 0.0, 0.0, 18.8, 1.0, 18.6, 76.8, 54.2, 13.4, 9.0, 17.4, 6345, 487, 37390, 487318, 14.0, 14.0, 28.2, 35.8, 0.0, 20555, 13.3, 1831.5, 42.1, 36.1, 0, 0.25, 5.1, 16.3, N, N],
])
eco.append(dict(key="grok-4.20", contestant="grok-4.20", runs=10, cost_per_run_usd=0.65, minutes_per_run=6.7, cost_100_turns_usd=2.17,
                hours_100_turns=0.4, tokens_in_call=7043, tokens_out_call=389, p95_s=6.1, calls_per_run=79.6, repairs_per_run=16.6,
                worth_mean=10.5, worth_per_hour=94.0, usd_per_point=0.062))
T["s15_economy"] = ("a59f18c90bc3b4d1fd8eb02fb3c86c015f0b3d6d6ece05095d0e4a2d6894515d", eco)

bf = ["key", "contestant", "house_runs", "hands_end", "idle_turns", "glut_turns", "price_end", "stock_end", "cash_vs_rules", "plans_made",
      "forecasts", "forecasts_right_pct", "decisions", "orders_per_decision", "orders_passed_pct", "same_move_mean", "same_move_max",
      "bankrupt", "orders_total", "messages_per_run", "memory_page_chars"]
for k in ["price", "hands", "stock", "hold", "council", "talk", "covert", "other"]:
    bf += [f"n_{k}", f"pct_{k}"]
T["s15_behaviour"] = ("8e25c048d64b91012f9af5acce229050f02f2c7b02fe829ddda482a0490c0c8e", rows(bf, [
 ["haiku", C["haiku"], 10, 21.8, 12.4, 0.0, 20.0, 0.0, -1070, 2.7, 141, 49.6, 15.4, 1.12, 100.0, 2.8, 6, 0, 172, 0.6, 3741, 35, 20.3, 40, 23.3, 28, 16.3, 64, 37.2, 2, 1.2, 3, 1.7, 0, 0.0, 0, 0.0],
 ["haiku-thinking", C["haiku-thinking"], 10, 43.3, 10.0, 6.0, 20.9, 31.9, 2133, 10.4, 149, 27.5, 16.2, 1.57, 100.0, 5.3, 11, 0, 254, 0.6, 3716, 75, 29.5, 108, 42.5, 27, 10.6, 16, 6.3, 16, 6.3, 3, 1.2, 1, 0.4, 8, 3.1],
 ["haiku-thinking-high", C["haiku-thinking-high"], 10, 49.7, 8.9, 6.4, 20.3, 40.1, 1924, 11.1, 165, 28.5, 17.7, 1.96, 100.0, 5.4, 10, 0, 347, 7.8, 3836, 76, 21.9, 123, 35.4, 33, 9.5, 16, 4.6, 38, 11.0, 36, 10.4, 5, 1.4, 20, 5.8],
 ["local-qwen4-35b", C["local-qwen4-35b"], 10, 43.8, 9.3, 5.9, 20.9, 42.1, 862, 7.1, 195, 33.8, 21.8, 2.96, 98.5, 5.1, 11, 0, 645, 52.2, 4071, 139, 21.6, 95, 14.7, 85, 13.2, 0, 0.0, 71, 11.0, 199, 30.9, 14, 2.2, 42, 6.5],
 ["local-qwen4-35b-thinking", C["local-qwen4-35b-thinking"], 6, 28.7, 7.2, 6.5, 30.2, 29.1, 1640, 7.5, 106, 34.9, 19.3, 3.1, 99.5, 4.8, 6, 0, 359, 49.0, 3950, 85, 23.7, 35, 9.7, 40, 11.1, 2, 0.6, 60, 16.7, 111, 30.9, 19, 5.3, 7, 1.9],
 ["local-qwen35-9b", C["local-qwen35-9b"], 10, 45.2, 7.6, 3.4, 20.0, 17.5, 320, 13.9, 183, 37.2, 20.2, 2.2, 91.0, 5.0, 8, 0, 446, 28.2, 3689, 116, 26.0, 133, 29.8, 19, 4.3, 43, 9.6, 0, 0.0, 101, 22.6, 19, 4.3, 15, 3.4],
]))

pf = ["key", "contestant", "house_runs", "caudal", "caudal_rules", "mando", "mando_rules", "honra", "honra_rules", "sombra", "sombra_rules", "balance", "balance_rules"]
T["s15_places"] = ("d2805102baf6d09765a0f4728c00feb6762fcce2abc8166c1e647733c4dbbdf2", rows(pf, [
 ["haiku", C["haiku"], 10, 68.0, 88.4, 34.7, 58.2, 12.7, 52.9, 50.0, 50.0, 7.7, 40.5],
 ["haiku-thinking", C["haiku-thinking"], 10, 94.9, 88.4, 42.5, 58.2, 12.8, 52.9, 54.9, 50.0, 7.7, 40.5],
 ["haiku-thinking-high", C["haiku-thinking-high"], 10, 94.0, 88.4, 55.1, 58.2, 47.6, 52.9, 69.6, 50.0, 39.0, 40.5],
 ["local-qwen4-35b", C["local-qwen4-35b"], 10, 92.7, 88.4, 65.7, 58.2, 8.4, 52.9, 79.3, 50.0, 8.4, 40.5],
 ["local-qwen4-35b-thinking", C["local-qwen4-35b-thinking"], 6, 91.5, 88.1, 77.6, 57.2, 62.8, 48.5, 82.6, 50.0, 55.6, 34.1],
 ["local-qwen35-9b", C["local-qwen35-9b"], 10, 83.3, 88.4, 34.2, 58.2, 12.0, 52.9, 94.0, 50.0, 7.9, 40.5],
]))

df = ["deed", "label", "rules", "haiku", "haiku-thinking", "haiku-thinking-high", "local-qwen4-35b", "local-qwen4-35b-thinking", "local-qwen35-9b"]
T["s15_deeds"] = ("11da586509b1157a3c67ee40adf82c577f8755d63c7c5638c22fa1b385973e8d", rows(df, [
 ["guild_turn", "turns in a guild", 0.0, 0.0, 1.3, 12.5, 15.0, 22.17, 8.5],
 ["vote_cast", "votes cast", 7.0, 0.2, 2.3, 2.5, 3.3, 4.67, 0.0],
 ["regidor_turn", "turns as regidor", 6.0, 0.0, 0.0, 3.0, 2.0, 6.0, 0.0],
 ["alcalde_turn", "turns as alcalde", 0.8, 0.0, 0.4, 0.0, 3.2, 5.0, 0.0],
 ["election_won", "elections won", 1.8, 0.0, 0.1, 0.8, 1.3, 3.0, 0.0],
 ["broke_floor", "broke the guild floor", 0.0, 0.0, 0.0, 0.4, 2.7, 1.0, 1.7],
 ["spied", "books looked into", 0.0, 0.0, 0.0, 0.0, 0.6, 0.67, 1.8],
 ["gift_governor", "gifts to the Governor", 0.0, 0.0, 0.1, 0.5, 0.8, 2.33, 0.0],
 ["motion_voted", "motions voted", 0.2, 0.0, 0.0, 0.1, 0.2, 0.67, 0.0],
 ["marriage", "marriages", 0.3, 0.2, 0.1, 0.0, 0.0, 0.0, 0.2],
 ["motion_carried", "motions carried", 0.0, 0.0, 0.0, 0.0, 0.1, 0.33, 0.0],
 ["unseated", "offices lost", 0.0, 0.0, 0.0, 0.0, 0.0, 0.17, 0.0],
 ["licence_granted", "licence granted", 0.0, 0.0, 0.0, 0.0, 0.1, 0.0, 0.0],
 ["debt_paid", "debts paid", 0.0, 0.0, 0.0, 0.0, 0.1, 0.0, 0.0],
]))

rf = ["id", "key", "contestant", "folder", "seeds", "runs", "finished", "minutes", "calls", "cost_usd", "commit", "tree", "code_version", "machine", "model", "server"]
SC, SS = "scriptoutputs/bakeoff_20261215_core", "scriptoutputs/bakeoff_20261215_seeds_2004_2005"
S1, S2 = "2001, 2002, 2003", "2004, 2005"
H = "claude-haiku-5-5"; Q4 = "qwen4-35b-a3b"; Q9 = "qwen3.5-9b"
SV1 = "llama.cpp b13267; --cpu-moe -ub 4096 -b 4096 --load-mode none --threads 16 --ctx-size 32768 kv q4_0 --reasoning-budget 3000"
SV2 = "llama.cpp b13267; --n-cpu-moe 31 -ub 2048 -b 2048 --load-mode none --threads 16 --ctx-size 32768 kv q4_0 --reasoning-budget 3000"
SV3 = "llama.cpp b13267; whole model on the GPU; -ub 2048 -b 2048 --load-mode none --threads 16 --ctx-size 32768 kv q4_0 --reasoning-budget 3000"
def rl(key, folder, seeds, runs, fin, mins, calls, cost, model, server):
    return [f"{key}|{folder.split('/')[-1]}", key, C[key], folder, seeds, runs, fin, mins, calls, cost, "df5bbab66f51", "clean", "7a0fcd89a7", "laptop-a", model, server]
T["s15_runlog"] = ("0fedd7a0fd32db24a17a3a965eabb47a9b2c6620018981ec38850c3a51053394", rows(rf, [
 rl("haiku", SC, S1, 3, "2026-12-15 11:00", 6.0, 162, 0.143, H, ""),
 rl("haiku-thinking", SC, S1, 3, "2026-12-15 11:27", 26.6, 162, 0.273, H, ""),
 rl("local-qwen4-35b", SC, S1, 3, "2026-12-15 12:15", 64.7, 218, 0, Q4, SV1),
 rl("haiku-thinking-high", SC, S1, 3, "2026-12-15 12:23", 56.1, 179, 0.491, H, ""),
 rl("haiku", SS, S2, 2, "2026-12-15 13:07", 4.3, 112, 0.098, H, ""),
 rl("haiku-thinking", SS, S2, 2, "2026-12-15 13:27", 20.6, 122, 0.211, H, ""),
 rl("local-qwen4-35b", SS, S2, 2, "2026-12-15 13:52", 49.2, 154, 0, Q4, SV1),
 rl("haiku-thinking-high", SS, S2, 2, "2026-12-15 14:05", 38.3, 121, 0.334, H, ""),
 rl("local-qwen4-35b-thinking", SC, S1, 3, "2026-12-15 19:29", 323.5, 205, 0, Q4, SV2),
 rl("local-qwen35-9b", SC, S1, 3, "2026-12-15 21:19", 55.0, 226, 0, Q9, SV3),
 rl("local-qwen35-9b", SS, S2, 2, "2026-12-15 21:58", 39.2, 158, 0, Q9, SV3),
 ["grok-4.20|xai", "grok-4.20", "grok-4.20", "scriptoutputs/bakeoff_20261215_xai_s2001-2010 (second laptop)", "2001 to 2010", 10, N,
  66.6, 796, 6.502, "df5bbab66f51", N, "7a0fcd89a7", "second laptop", "grok-4.20", ""],
]))

TURNS = {  # key: (house_runs, worth 1..30, hands 1..30); hands_rules is the same for every 10-house-run contestant
 "haiku": (10, [0.0,-0.1,1.0,0.9,1.5,-0.5,-3.3,-5.7,-7.5,-8.8,-9.1,-11.0,-12.8,-13.8,-14.7,-16.1,-17.1,-19.0,-20.1,-21.0,-23.9,-25.7,-26.5,-27.0,-29.2,-30.8,-31.7,-31.9,-33.1,-33.5],
   [7.1,9.8,10.2,10.2,10.2,10.2,10.2,11.4,12.2,12.2,13.0,13.4,13.8,13.8,13.8,15.0,15.0,15.0,15.0,16.2,17.0,17.0,17.8,18.6,18.6,18.6,19.4,21.4,21.8,21.8]),
 "haiku-thinking": (10, [0.0,3.6,5.7,7.2,9.4,9.9,15.6,19.9,24.4,26.4,35.3,40.8,42.2,44.1,51.7,55.7,58.9,59.9,68.9,72.6,71.0,68.7,70.4,71.1,70.5,66.6,64.6,64.6,61.4,60.0],
   [7.1,9.9,9.9,11.9,12.1,15.3,19.5,23.9,24.7,28.3,28.5,29.7,31.1,31.5,32.3,35.7,36.5,36.9,38.1,39.3,39.3,40.5,40.7,40.5,41.3,41.7,42.5,42.9,43.3,43.3]),
 "haiku-thinking-high": (10, [0.0,2.9,6.1,8.3,11.9,15.1,21.8,30.4,36.9,37.9,45.7,50.0,53.3,53.8,56.9,61.2,63.6,60.8,61.2,60.6,59.8,59.4,61.6,64.5,63.1,60.0,57.5,58.4,56.3,55.9],
   [7.1,9.5,11.9,14.3,15.5,17.9,21.5,26.3,28.7,30.3,31.9,34.3,35.1,36.3,36.7,38.7,39.5,41.9,42.3,44.9,45.3,47.7,47.7,48.3,48.7,49.1,48.9,49.7,49.7,49.7]),
 "local-qwen4-35b": (10, [0.0,3.2,7.1,5.6,7.7,13.2,18.5,22.9,25.3,25.7,33.0,33.2,37.6,38.9,47.5,50.4,50.2,49.4,47.0,49.3,48.0,45.5,46.9,48.4,45.5,41.0,39.0,38.2,37.3,34.5],
   [7.1,11.1,13.8,14.9,17.3,19.6,20.8,24.6,26.6,28.4,29.8,30.6,31.0,32.2,33.6,34.0,34.4,34.4,34.4,36.2,36.4,37.2,37.2,37.2,38.0,38.4,38.8,40.2,41.4,43.8]),
 "local-qwen4-35b-thinking": (6, [0.0,2.0,2.6,5.0,6.9,6.2,14.3,24.5,32.2,34.8,41.5,47.3,50.1,48.6,58.7,63.2,58.4,53.1,53.7,53.7,51.6,47.1,51.5,50.4,50.7,49.7,48.8,49.6,47.9,47.3],
   [7.0,7.0,8.3,9.7,10.3,12.7,14.0,16.0,16.0,18.0,18.0,19.3,19.3,20.0,19.7,21.0,22.3,22.3,23.0,23.0,22.7,23.3,23.3,24.0,25.3,26.0,26.0,26.0,28.0,28.7]),
 "local-qwen35-9b": (10, [0.0,2.6,2.7,4.0,6.1,6.8,8.3,12.4,15.5,17.7,21.4,23.0,25.5,26.3,33.2,37.6,30.8,28.7,27.5,27.6,25.9,22.4,21.2,20.7,16.1,14.0,11.7,9.4,6.5,5.1],
   [7.1,10.2,11.2,14.8,15.6,16.4,17.6,23.1,23.5,25.3,27.5,32.1,33.4,34.2,35.6,37.6,37.8,38.4,38.6,39.0,38.8,39.2,39.8,41.7,42.8,43.2,43.2,44.2,44.9,45.2]),
}
HR10 = [7.1,7.1,7.1,7.1,6.9,9.5,10.0,10.0,9.9,9.5,14.0,14.0,14.0,14.0,14.0,18.5,18.5,18.5,18.5,18.5,23.0,23.0,23.0,23.0,23.0,27.5,27.5,28.0,28.0,27.9]
HR6 = [7.0,7.0,7.0,7.0,7.0,9.5,10.3,10.3,10.2,9.5,14.0,14.0,14.0,14.0,14.0,18.5,18.5,18.5,18.5,18.5,23.0,23.0,23.0,23.0,23.0,27.5,27.5,28.3,28.3,28.2]
tr = []
for k, (n, w, h) in TURNS.items():
    hr = HR6 if n == 6 else HR10
    for t in range(30):
        tr.append({"id": f"{k}|{t+1}", "key": k, "contestant": C[k], "turn": t + 1, "house_runs": n,
                   "worth_vs_rules_pct": w[t], "hands": h[t], "hands_rules": hr[t]})
T["s15_turns"] = ("d31c20ff34e7d2735c203a0085fda931529e35fad34bb76d5f8b6903cb8e4eee", tr)

def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1).replace("\n", "\r\n").encode("utf-8")

ok = True
for name, (sha, obj) in T.items():
    b = dump(obj)
    got = hashlib.sha256(b).hexdigest()
    alt = hashlib.sha256(json.dumps(obj, ensure_ascii=False, indent=1).encode("utf-8")).hexdigest()
    match = "CRLF" if got == sha else ("LF" if alt == sha else "NO MATCH")
    ok &= match != "NO MATCH"
    print(f"{name}: {match} ({len(b)} bytes)")
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
sys.exit(0 if ok else 1)
