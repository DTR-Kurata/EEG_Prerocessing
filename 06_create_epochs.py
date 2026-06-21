# -*- coding: utf-8 -*-
"""
Created on Thu Dec 11 14:28:44 2025

@author: Kurata

このコードは Shift + Enter で実行します
"""

import mne
import os
import numpy as np
import scipy.io

mne.viz.set_browser_backend('qt')

print('import packages')

# ----------------------------
# >>> セル 1: エポック作成と不良エポック除去
# ----------------------------

# --- パラメータ設定 ---
python_dir = r'D:\Experiment'
experiment_date_subj = '20260305_C16'

set_num = 15

event_num = (set_num - 1) % 5 + 1

# event_num = 2
# ex: event_num = 1 >> 'Stimulus/S  1' event_id = 1

tmin = -3.0 
tmax = 5.0  

trigger_name = f'Stimulus/S {event_num:>2}'
# トリガー名を自動生成 (BrainVision形式に合わせて右詰め2桁: 'Stimulus/S  1', 'Stimulus/S 10' 等)

event_id = {trigger_name: event_num}
# イベントIDを event_num に設定 (例: {'Stimulus/S  1': 1})

analysis_comment_in = 'analysis_04car' 
analysis_comment_out = 'analysis_05epoch' 

# --- データ読み込み ---
print(r"\n========================================================")
print(f"--- セット {set_num} の処理を開始 ---")

subject_dir = os.path.join(python_dir, experiment_date_subj)
load_dir = os.path.join(subject_dir, f'{experiment_date_subj}_{analysis_comment_in}')
save_dir = os.path.join(subject_dir, f'{experiment_date_subj}_{analysis_comment_out}')

load_fif_filename = os.path.join(load_dir, f'{experiment_date_subj}_{set_num:04d}_car_raw.fif')

if not os.path.isfile(load_fif_filename):
    print(f"警告: {load_fif_filename} が見つかりません")
    raise FileNotFoundError("指定された car_raw ファイルが見つかりません")

print(f"読み込み中: {load_fif_filename}")
raw_car = mne.io.read_raw_fif(load_fif_filename, preload=True)

# --- MNE Epochs の作成 ---
print(f"アノテーション '{trigger_name}' からイベントを抽出中...")

try:
    events, event_dict_from_annot = mne.events_from_annotations(raw_car, event_id=event_id)
except ValueError:
    events = np.array([])

if len(events) == 0:
    print(f"警告: セット {set_num} で '{trigger_name}' が見つかりませんでした")
else:
    print(f"使用したトリガー: '{trigger_name}' (ID: {event_num})")
    print(f"エポックした試行数: {len(events)}")
    
    epoch = mne.Epochs(raw_car, events, event_id=event_id, 
                       tmin=tmin, tmax=tmax, 
                       preload=True,
                       baseline=None,
                       reject=None)

    print("\n>>> エポックを表示します")
    print(">>> 除去するエポックをマークしてください")
    print(">>> 選択が終わったら、ウィンドウを閉じてください")

    # epoch.plot(n_epochs=1, 
    #            n_channels=70,
    #            scalings=dict(eeg=25e-6, emg=60e-6, eog=150e-6),
    #            block=True,
    #            events=events)
    # 修正版: picks を追加して、EOG/EMG を明示的に選択
    epoch.plot(n_epochs=1, 
               n_channels=70,             # 全チャンネル数以上を指定
               picks=['eeg', 'emg', 'eog'], # ★ここが重要です。明示的に含めます
               scalings=dict(eeg=10e-6, emg=60e-6, eog=150e-6),
               block=True,
               events=events)

    bad_epoch_indices = [i for i, log in enumerate(epoch.drop_log) if log == ('USER',) or log == ('BAD_MANUAL',)]
    print(f"\n>>> セット {set_num} で除去された不良エポック (0-indexed):")
    print(f"{bad_epoch_indices}")
    print(">>> 不良エポックの選択が完了しました")


#%%
# ----------------------------
# >>> セル 2: 保存 と 最終確認プロット
# ----------------------------

if 'epoch' not in locals():
    print("エラー: セル1が実行されなかったか、イベントが見つかりませんでした")
    if 'raw_car' in locals():
        del raw_car
else:
    print(f"\n--- セット {set_num} の処理を開始")

    if not os.path.isdir(save_dir):
        os.makedirs(save_dir)
        print(f"作成したディレクトリ: {save_dir}")

    epoch_trigger_type = 'events' 

    # 1. .fif ファイルの保存
    save_fif_filename = os.path.join(save_dir, f'{experiment_date_subj}_{set_num:04d}_{epoch_trigger_type}_epo.fif')
    print(f"エポック(.fif)を保存中: {save_fif_filename}")
    epoch.save(save_fif_filename, overwrite=True)

    # 2. .mat ファイルの保存 (復活)
    save_mat_filename = os.path.join(save_dir, f'{experiment_date_subj}_{set_num:04d}_{epoch_trigger_type}_epo.mat')
    print(f"ログ(.mat)を保存中: {save_mat_filename}")
    drop_epoch_log = epoch.drop_log
    scipy.io.savemat(save_mat_filename, 
                     mdict={'drop_epoch_log': drop_epoch_log, 
                            'event_id_dict': event_id,
                            'tmin': tmin,
                            'tmax': tmax})

    # 3. .txt ファイルの保存 (復活)
    save_txt_filename = os.path.join(save_dir, f'{experiment_date_subj}_{set_num:04d}_{epoch_trigger_type}_epo.txt')
    print(f"ログ(.txt)を保存中: {save_txt_filename}")
    
    # 不良エポックのインデックスを取得
    bad_epoch_indices = [i for i, log in enumerate(drop_epoch_log) if log == ('USER',) or log == ('BAD_MANUAL',)]
    
    try:
        with open(save_txt_filename, 'w') as f:
            f.write(f'set_num: {set_num}\n')
            f.write(f'epoch_trigger_type: {trigger_name}\n')
            f.write(f'tmin: {tmin} s, tmax: {tmax} s\n')
            f.write('index of rejected epoch (USER/BAD_MANUAL): '+ ' '.join(map(str, bad_epoch_indices)))
    except Exception as e:
        print(f"警告: ログファイルの書き込みに失敗しました - {e}")
        
    print(f"除去された不良エポック (0-indexed): {bad_epoch_indices}")
    print(f"保存された試行数 : {len(epoch)}")

    del raw_car, events, epoch
    print(f"\n--- セット {set_num} のエポック作成が完了しました ---")
    