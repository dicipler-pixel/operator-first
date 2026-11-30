# Live export, 30 Nov 13:36Z (same format as LIVE_EXPORT_20261124T0205Z)

- `rows_ac.csv` and `rows_stable.csv` have one line per row. Columns: cid, status, record, k_teams, our_best_credited (from our submission history as of 29 Nov 23:31Z; we have sent nothing since), our_gap, we_hold_record, tie_now_pays, beat_pays.
- `short163_new_records_le60.csv` lists the 163 records set since 24 Nov that are now held by 4 or fewer teams, with a record of 60 or less. Columns: cid, old_record, new_record, k_now, start_len.
- For the pass over your 3,331 roads: a road scores only if it is at or under `record`. A tie pays 2^-k_teams.
