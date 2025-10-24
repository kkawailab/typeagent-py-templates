# GitHubへのアップロード手順

このガイドでは、typeagent-py-templatesをGitHubにアップロードする方法を説明します。

## 方法1: GitHub Webインターフェースを使用（最も簡単）

### ステップ1: 新しいリポジトリを作成

1. [GitHub](https://github.com)にログイン
2. 右上の「+」アイコンをクリック → 「New repository」を選択
3. リポジトリ情報を入力：
   - **Repository name**: `typeagent-py-templates`
   - **Description**: `Guidoが作ったStructured RAG実装「typeagent_py」のテンプレート集`
   - **Public** または **Private** を選択
   - 「Initialize this repository with a README」は**チェックしない**（既にREADMEがあるため）
4. 「Create repository」をクリック

### ステップ2: ファイルをアップロード

1. 作成したリポジトリのページで「uploading an existing file」をクリック
2. 以下のファイルをドラッグ&ドロップ：
   - `README.md`
   - `typeagent_template.py`
   - `typeagent_utils.py`
   - `typeagent_template.ipynb`
   - `.gitignore`
   - `sample_data.json`
   - `sample_data.csv`
3. Commit messageを入力（例：「Initial commit: Add typeagent templates」）
4. 「Commit changes」をクリック

## 方法2: Git コマンドラインを使用（推奨）

### 前提条件

- Gitがインストールされていること
- GitHubアカウントがあること
- SSH鍵またはPersonal Access Tokenが設定されていること

### ステップ1: 新しいリポジトリを作成

GitHubで新しいリポジトリを作成（方法1のステップ1と同じ）

### ステップ2: ローカルでGitリポジトリを初期化

```bash
cd /path/to/typeagent-py-templates

# Gitリポジトリを初期化
git init

# すべてのファイルをステージング
git add .

# 初回コミット
git commit -m "Initial commit: Add typeagent templates"

# メインブランチの名前を設定（必要に応じて）
git branch -M main

# リモートリポジトリを追加（YOUR_USERNAMEを自分のユーザー名に置き換える）
git remote add origin https://github.com/YOUR_USERNAME/typeagent-py-templates.git

# プッシュ
git push -u origin main
```

### SSH を使用する場合

```bash
# SSHでリモートリポジトリを追加
git remote add origin git@github.com:YOUR_USERNAME/typeagent-py-templates.git

# プッシュ
git push -u origin main
```

## 方法3: GitHub Desktop を使用

### ステップ1: GitHub Desktop をインストール

[GitHub Desktop](https://desktop.github.com/)をダウンロードしてインストール

### ステップ2: リポジトリを作成

1. GitHub Desktop を起動
2. 「File」→「New repository」を選択
3. 情報を入力：
   - **Name**: `typeagent-py-templates`
   - **Local path**: typeagent-py-templatesフォルダの親ディレクトリを選択
4. 「Create repository」をクリック

### ステップ3: ファイルをコミット

1. 変更されたファイルが自動的に表示される
2. Commit messageを入力
3. 「Commit to main」をクリック

### ステップ4: GitHubにプッシュ

1. 「Publish repository」をクリック
2. Public/Private を選択
3. 「Publish repository」をクリック

## Personal Access Token (PAT) の作成方法

HTTPSでプッシュする場合、Personal Access Tokenが必要です。

### ステップ1: トークンを生成

1. GitHubの「Settings」→「Developer settings」→「Personal access tokens」→「Tokens (classic)」
2. 「Generate new token」→「Generate new token (classic)」をクリック
3. 設定：
   - **Note**: `typeagent-templates`
   - **Expiration**: 適切な期限を選択
   - **Scopes**: `repo` にチェック
4. 「Generate token」をクリック
5. **トークンをコピーして安全な場所に保存**（再表示されません）

### ステップ2: トークンを使用

```bash
# リモートリポジトリを追加（トークンを使用）
git remote add origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/typeagent-py-templates.git

# または、プッシュ時にユーザー名とトークンを入力
git push -u origin main
# Username: YOUR_USERNAME
# Password: YOUR_TOKEN
```

## リポジトリ作成後の推奨設定

### 1. リポジトリの説明を追加

GitHubのリポジトリページで：
- 「About」の歯車アイコンをクリック
- Description: `Guidoが作ったStructured RAG実装「typeagent_py」のテンプレート集`
- Topics: `python`, `rag`, `structured-rag`, `typeagent`, `llm`, `openai`
- 「Save changes」をクリック

### 2. ライセンスを追加

```bash
# MITライセンスの例
touch LICENSE
# LICENSEファイルに適切なライセンステキストを追加
git add LICENSE
git commit -m "Add MIT License"
git push
```

### 3. GitHub Pages を有効化（オプション）

1. リポジトリの「Settings」→「Pages」
2. Source: `Deploy from a branch`
3. Branch: `main` / `root`
4. 「Save」をクリック

## トラブルシューティング

### エラー: "remote origin already exists"

```bash
# 既存のリモートを削除
git remote remove origin

# 新しいリモートを追加
git remote add origin https://github.com/YOUR_USERNAME/typeagent-py-templates.git
```

### エラー: "failed to push some refs"

```bash
# リモートの変更をプル
git pull origin main --rebase

# 再度プッシュ
git push -u origin main
```

### エラー: "Authentication failed"

- Personal Access Tokenが正しいか確認
- トークンに適切な権限（repo）があるか確認
- トークンの有効期限が切れていないか確認

## 次のステップ

1. **README.mdを更新**: リポジトリURLやバッジを追加
2. **CONTRIBUTING.mdを追加**: 貢献ガイドライン
3. **Issuesを有効化**: バグ報告や機能要望
4. **Actionsを設定**: CI/CDパイプライン（オプション）

## 参考リンク

- [GitHub Docs - Creating a new repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)
- [GitHub Docs - Adding a file to a repository](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
- [GitHub Docs - Managing your personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)

---

**困ったときは**: [GitHub Support](https://support.github.com/)
