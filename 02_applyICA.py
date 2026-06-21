"""
Created on Fri Nov 07 13:40:10 2025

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

# set_nums = [1]
set_nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]


# ----------------------------
#    入力fifファイルの場所
# ----------------------------
analysis_comment_in = '01raw_fif' 

# ----------------------------
#    出力_ica.fifの場所
# ----------------------------
analysis_comment_out = '02applied_ica'


# ----------------------------
#         メイン処理
# ----------------------------

print(f"--- ICA適用開始: {experiment_date_subj} ---")

subject_dir = os.path.join(python_dir, experiment_date_subj)
load_dir = os.path.join(subject_dir, f'{experiment_date_subj}_analysis_{analysis_comment_in}')
save_dir = os.path.join(subject_dir, f'{experiment_date_subj}_analysis_{analysis_comment_out}')

if not os.path.isdir(save_dir):
    os.makedirs(save_dir)
    print(f"作成したディレクトリ: {save_dir}")

for now_set_num in set_nums:
    print(f"\n--- セット {now_set_num} の処理中 ---")
    
    load_fif_filename = os.path.join(load_dir, f'{experiment_date_subj}_{now_set_num:04d}_raw.fif')
    save_ica_filename = os.path.join(save_dir, f'{experiment_date_subj}_{now_set_num:04d}_ica.fif')

    if not os.path.isfile(load_fif_filename):
        print(f"警告: {load_fif_filename} が見つかりません。スキップします。")
        continue
        
    print(f"読み込み中: {load_fif_filename}")
    raw = mne.io.read_raw_fif(load_fif_filename, preload=True)
    
    print("モンタージュを設定中 (easycap-M1)...")
    montage = mne.channels.make_standard_montage('easycap-M1')
    raw.set_montage(montage, on_missing='ignore')

    print("ICAを計算中……")
    
    ica = mne.preprocessing.ICA(n_components=30, 
                                method='infomax',
                                # 'fastica', 'infomax', 'extended-infomax', 'picard'
                                max_iter='auto',
                                random_state=97) # 再現性のために乱数シードを固定
    
    ica.fit(raw, picks=['eeg'])
    
    print(f"ICAの結果を保存中: {save_ica_filename}")
    
    ica.save(save_ica_filename, overwrite=True)

    del raw, ica # メモリ解放

print("\n--- 全てのICA処理が完了しました ---")
