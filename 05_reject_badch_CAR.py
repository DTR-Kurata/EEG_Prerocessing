# -*- coding: utf-8 -*-
"""
Created on Wed Nov 12 14:04:55 2025

@author: Kurata

このコードは shift + Enter を使用して実行します
"""

#%%
import mne
import os

print('import packages')

# ----------------------------
# >>> bad channel rejection
# ----------------------------

# --- パラメータ設定 ---
python_dir = r'D:\Experiment'

experiment_date_subj = '20260305_C16'

set_num = 7

analysis_comment_in = 'analysis_03ica_rejected'
analysis_comment_out = 'analysis_04car' 

# --- データ読み込み ---
print(r"========================================================")
print(f"--- セット {set_num} の処理を開始 ---")

subject_dir = os.path.join(python_dir, experiment_date_subj)
load_dir = os.path.join(subject_dir, f'{experiment_date_subj}_{analysis_comment_in}')
save_dir = os.path.join(subject_dir, f'{experiment_date_subj}_{analysis_comment_out}')

load_fif_filename = os.path.join(load_dir, f'{experiment_date_subj}_{set_num:04d}_reconst_raw.fif')

if not os.path.isfile(load_fif_filename):
    print(f"警告: {load_fif_filename} が見つかりません")
    raise FileNotFoundError("指定された reconst_raw ファイルが見つかりません")

print(f"読み込み中: {load_fif_filename}")
raw_reconst = mne.io.read_raw_fif(load_fif_filename, preload=True)

print("\n>>> 波形を表示")
print(">>> きたないチャンネルをグレーアウトさせる")
print(">>> 選択が終わったら、ウィンドウを閉じてください。")

raw_reconst.plot(n_channels=40, scalings=dict(eeg=25e-6, emg=60e-6), block=True)

print(f"\n>>> セット {set_num} で選択された不良チャネル:")
print(f"{raw_reconst.info['bads']}")
print(">>> 不良チャネルの選択が完了")

#%%
# ----------------------------
# >>> セル 2: CAR適用と保存
# ----------------------------

if 'raw_reconst' not in locals():
    print("エラー: セル1が実行されていません。セル1を先に実行してください。")
    raise RuntimeError("raw_reconst オブジェクトがメモリにありません。")

print(f"\n--- セット {set_num} の CAR 適用と保存 ---")

print("CAR (Common Average Reference) を適用中...")
raw_reconst.set_eeg_reference(ref_channels='average', ch_type='eeg')

# raw_reconst.plot(n_channels=40, scalings=dict(eeg=25e-6, emg=60e-6), block=True)

if not os.path.isdir(save_dir):
    os.makedirs(save_dir)
    print(f"作成したディレクトリ: {save_dir}")

save_fif_filename = os.path.join(save_dir, f'{experiment_date_subj}_{set_num:04d}_car_raw.fif')
print(f"保存中: {save_fif_filename}")
raw_reconst.save(save_fif_filename, overwrite=True)

save_txt_filename = os.path.join(save_dir, f'{experiment_date_subj}_{set_num:04d}_car_raw.txt')
print(f"ログを保存中: {save_txt_filename}")
try:
    with open(save_txt_filename, 'w') as f:
        f.write(f'set_num: {set_num}\n') 
        f.write('bad_channels: '+ ' '.join(map(str, raw_reconst.info['bads'])))
except Exception as e:
    print(f"警告: ログファイルの書き込みに失敗しました - {e}")

print(f"除去されたチャンネル: {raw_reconst.info['bads']}")

del raw_reconst # メモリを解放

print(f"\n--- セット {set_num} の CAR 適用が完了しました★ ---")

