# -*- coding: utf-8 -*-
"""
Created on Sun Nov  9 23:36:10 2025

@author: Kurata
"""

import os
import mne

print('import packages')

# ----------------------------
#         パラメータ設定
# ----------------------------
python_dir = r'D:\Experiment'

experiment_date_subj = '20260305_C16'
# set_nums = [5]
set_nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15] # 1～15
# set_nums = [1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]

analysis_comment_raw = '01raw_fif'
analysis_comment_ica = '02applied_ica' 
analysis_comment_out = '03ica_rejected'

EXCLUDE_COMPONENTS_DICT = {
    1: [0, 1, 6, 8, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    2: [0, 2, 5, 6, 10, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    3: [0, 1, 4, 5, 7, 9, 10, 12, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    4: [0, 1, 5, 7, 8, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 27, 28, 29],
    5: [0, 1, 3, 6, 11, 12, 18, 19, 22, 23, 24, 25, 26, 27, 28, 29],
    6: [0, 1, 4, 7, 11, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    7: [0, 1, 4, 12, 15, 18, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29],
    8: [0, 1, 4, 6, 8, 12, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    9: [0, 1, 5, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    10: [0, 1, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    11: [0, 2, 4, 7, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    12: [0, 1, 3, 9, 10, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    13: [0, 1, 9, 13, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    14: [0, 1, 5, 13, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29],
    15: [0, 1, 2, 5, 6, 10, 11, 12, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29]
}

# EXCLUDE_COMPONENTS_DICT = {
    # 5: [0, 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29]
# }


# ----------------------------
#         メイン処理
# ----------------------------
print(f"--- ICAコンポーネント除去バッチ処理を開始: {experiment_date_subj} ---")

subject_dir = os.path.join(python_dir, experiment_date_subj)
load_raw_dir = os.path.join(subject_dir, f'{experiment_date_subj}_analysis_{analysis_comment_raw}')
load_ica_dir = os.path.join(subject_dir, f'{experiment_date_subj}_analysis_{analysis_comment_ica}')
save_dir = os.path.join(subject_dir, f'{experiment_date_subj}_analysis_{analysis_comment_out}')

if not os.path.isdir(save_dir):
    os.makedirs(save_dir)
    print(f"作成したディレクトリ: {save_dir}")

for now_set_num in set_nums:
    print("\n========================================================")
    print(f"--- セット {now_set_num} の処理中 ---")
    
    exclude_list = EXCLUDE_COMPONENTS_DICT.get(now_set_num)
    
    if exclude_list is None:
        print(f"警告: セット {now_set_num} の除外リストが EXCLUDE_COMPONENTS_DICT に見つかりません。スキップします。")
        continue
        
    exclude_list.sort()
    print(f"除外するコンポーネント: {exclude_list}")

    load_raw_filename = os.path.join(load_raw_dir, f'{experiment_date_subj}_{now_set_num:04d}_raw.fif')
    load_ica_filename = os.path.join(load_ica_dir, f'{experiment_date_subj}_{now_set_num:04d}_ica.fif')
    
    save_fif_filename = os.path.join(save_dir, f'{experiment_date_subj}_{now_set_num:04d}_reconst_raw.fif')
    save_txt_filename = os.path.join(save_dir, f'{experiment_date_subj}_{now_set_num:04d}_reconst_raw.txt')

    if not (os.path.isfile(load_raw_filename) and os.path.isfile(load_ica_filename)):
        print(f"警告: {load_raw_filename} または {load_ica_filename} が見つかりません。スキップします。")
        continue

    print(f"読み込み中: {load_raw_filename}")
    raw = mne.io.read_raw_fif(load_raw_filename, preload=True)
    
    print(f"読み込み中: {load_ica_filename}")
    ica = mne.preprocessing.read_ica(load_ica_filename)

    raw_reconst = raw.copy()
    ica.exclude = exclude_list
    
    print("ICAコンポーネントを除去中...")
    
    ica.apply(raw_reconst)
    
    print(f"保存中: {save_fif_filename}")
    raw_reconst.save(save_fif_filename, overwrite=True)
    
    print(f"ログを保存中: {save_txt_filename}")
    
    try:
        total_comps_set = set(range(ica.n_components_))
        exclude_set = set(exclude_list)
        include_list = sorted(list(total_comps_set - exclude_set))

        with open(save_txt_filename, 'w') as f:
            f.write(f'set_num: {now_set_num}\n')
            f.write('exclude component : '+ ' '.join(map(str, exclude_list)))
            # 4. include_list を新しい行に追記
            f.write('\ninclude_component : ' + ' '.join(map(str, include_list)))
            
    except Exception as e:
        print(f"警告: ログファイルの書き込みに失敗しました - {e}")

    del raw, ica, raw_reconst

print("\n========================================================")
print("--- 全てのセットのICAコンポーネント除去が完了しました ---")
