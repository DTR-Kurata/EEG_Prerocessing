"""
Created on Sun Oct 19 23:48:35 2025

@author: Kurata
"""
import os
import mne

print('import packages')

# ----------------------------
#         パラメータ設定
# ----------------------------

python_dir = r"D:\Experiment"

experiment_date_subj = '20260305_C16'

# set_nums = [1]
set_nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]

# 変換後の.fifファイルを保存するディレクトリ名
analysis_comment = '01raw_fif'

# ----------------------------
#         メイン処理
# ----------------------------

print(f"converting: {experiment_date_subj}")

# 被験者データがあるディレクトリ (例: ...\data\20250929_C03)
subject_dir = os.path.join(python_dir, experiment_date_subj)

# 変換した.fifを保存する解析ディレクトリ (例: ...\data\2025****_***\2025****_***_analysis_raw_fif)
save_dir = os.path.join(subject_dir, f'{experiment_date_subj}_analysis_{analysis_comment}')

# 保存ディレクトリがなければ作成する
if not os.path.isdir(save_dir):
    os.makedirs(save_dir)
    print(f"作成したディレクトリ: {save_dir}")

for now_set_num in set_nums:
    print(f"\n--- セット {now_set_num} の処理中 ---")
    
    # vhdrファイルのパス
    vhdr_dir_filename = os.path.join(subject_dir, f'{experiment_date_subj}_{now_set_num:04d}.vhdr')

    # 保存するfifファイルのパス
    # _raw.fif という名前で保存
    save_dir_filename = os.path.join(save_dir, f'{experiment_date_subj}_{now_set_num:04d}_raw.fif')

    # ファイルの存在チェック
    if not os.path.isfile(vhdr_dir_filename):
        print(f"警告: {vhdr_dir_filename} が見つかりません。スキップします。")
        continue
        
    if os.path.isfile(save_dir_filename):
        print(f"情報: {save_dir_filename} は既に存在します。スキップします。")
        continue

    # vhdr の読み込み
    print(f"読み込み中: {vhdr_dir_filename}")
    raw = mne.io.read_raw_brainvision(vhdr_dir_filename, preload=True)
    
    print("チャンネルタイプを設定中...")
    raw.set_channel_types({'EMG_thumb': 'emg', 'EMG_4finger': 'emg', 'EMG_left': 'emg', 'EOG_V': 'eog', 'EOG_H': 'eog'})

    # fif 形式で保存
    print(f"保存中: {save_dir_filename}")
    raw.save(save_dir_filename, overwrite=False)

    del raw

print("\n--- 全ての変換処理が完了しました ---")
