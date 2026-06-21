# -*- coding: utf-8 -*-
"""
Created on Sun Nov  9 23:10:22 2025

@author: Kurata

このコードは shift + Enter を使用して実行します

"""

#%%
import mne
import os
from mne_icalabel import label_components
import matplotlib.pyplot as plt 
import numpy as np

# mne.viz.set_browser_backend('matplotlib') 

print('import packages')

# ----------------------------
# >>> セル 1: 処理の実行 (設定 ・ 読み込み ・ プロット)
# ----------------------------

# --- パラメータ設定 ---
python_dir = r'D:\Experiment'

experiment_date_subj = '20260305_C16'

set_num = 15

analysis_comment_raw = '01raw_fif'
analysis_comment_ica = '02applied_ica' 

# --- データ読み込み ---
print(r"\n========================================================")
print(f"--- セット {set_num} の処理を開始 ---")

subject_dir = os.path.join(python_dir, experiment_date_subj)
load_raw_dir = os.path.join(subject_dir, f'{experiment_date_subj}_analysis_{analysis_comment_raw}')
load_ica_dir = os.path.join(subject_dir, f'{experiment_date_subj}_analysis_{analysis_comment_ica}')

load_raw_filename = os.path.join(load_raw_dir, f'{experiment_date_subj}_{set_num:04d}_raw.fif')
load_ica_filename = os.path.join(load_ica_dir, f'{experiment_date_subj}_{set_num:04d}_ica.fif')

if not (os.path.isfile(load_raw_filename) and os.path.isfile(load_ica_filename)):
    print(f"警告: {load_raw_filename} または {load_ica_filename} が見つかりません。")
    raise FileNotFoundError("指定された raw または ica ファイルが見つかりません。")

print(f"読み込み中: {load_raw_filename}")
raw = mne.io.read_raw_fif(load_raw_filename, preload=True)


print(f"読み込み中: {load_ica_filename}")
ica = mne.preprocessing.read_ica(load_ica_filename)

montage = mne.channels.make_standard_montage('easycap-M1')
raw.set_montage(montage, on_missing='ignore')
ica.info = raw.info

print(">>> データ読み込み完了")

print("mne-icalabel でコンポーネントを自動分類中...")
ic_labels = label_components(raw, ica, method="iclabel")

print("\n--- [ あくまでヒント ] ICLabel 自動分類の結果 ---")
labels_list = ic_labels['labels']
proba_list = ic_labels['y_pred_proba'] 
for i, label in enumerate(labels_list):
    winning_prob = proba_list[i]
    print(f"  Comp {i:02d}: {label:<16} {(winning_prob*100):.0f} %")
print("--------------------------------------")


# Gemini先生がお書きになった素晴らしいウィンドウ表示の実装
# 1. 左右の列のテキスト文字列を作成
label_text_left = ""
label_text_right = ""

n_comps = len(labels_list)
mid_point = int(np.ceil(n_comps / 2)) 

# 左列 (Comp 00 から 14)
for i in range(mid_point):
    label = labels_list[i]
    prob = proba_list[i]
    label_text_left += f"  Comp {i:02d}: {label:<16} {(prob*100):.0f} %\n"

# 右列 (Comp 15 から 29)
for i in range(mid_point, n_comps):
    label = labels_list[i]
    prob = proba_list[i]
    label_text_right += f"  Comp {i:02d}: {label:<16} {(prob*100):.0f} %\n"

# 2. Matplotlib で新しいウィンドウ (Figure) を作成
fig_text, ax = plt.subplots(figsize=(9, 6)) # (figsize=(幅, 高さ)
plt.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.01) # 余白を最小限にする

# 3. 軸を消して、テキストを描画
ax.axis('off')
fig_text.suptitle(f"[Hints] ICLabel Probability (Set {set_num})", fontsize=12)

# 左列のテキストを配置
ax.text(0.01, 0.95, # (x, y) 座標
        label_text_left,  # 表示するテキスト
        ha='left',      # 水平揃え (左)
        va='top',       # 垂直揃え (上)
        family='monospace', # 等幅フォント
        fontsize=10)

# 右列のテキストを配置
ax.text(0.51, 0.95, # (x, y) 座標
        label_text_right, # 表示するテキスト
        ha='left',
        va='top',
        family='monospace',
        fontsize=10)
# Gemini先生の部分 おわり

# --- プロット描画 ---
print(">>> 波形を表示します")
# (show=False は Spyder のセル実行では不要です)
ica.plot_sources(raw)

print(">>> トポグラフを表示します")
print(">>> 除外したいコンポーネントを選択")
# (show=False は Spyder のセル実行では不要です)
ica.plot_components()

print(">>> プロットが表示されました。")
print(">>> 波形をクリックして除去するコンポーネントをグレーアウトさせる")

#%%
# ----------------------------
# >>> セル 2: 結果確認
# ----------------------------
# (セル1でクリックした後、このセルで Shift+Enter)

final_exclude_list = sorted(ica.exclude)
print(r"********************************************************")
print(f">>> セット {set_num} の除去リスト: {set_num}: {final_exclude_list}")
print(r"********************************************************")

# (このリストを、次の "apply_ica_rejection.py" スクリプト用にメモしてください)