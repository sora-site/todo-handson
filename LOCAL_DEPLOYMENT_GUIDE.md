# ローカルデプロイメントガイド

## デプロイ成功 ✅

アプリケーションが正常にローカル環境にデプロイされました！

---

## 🚀 起動中のサービス

### バックエンド API
- **URL**: http://localhost:8000
- **API ドキュメント**: http://localhost:8000/docs
- **ヘルスチェック**: http://localhost:8000/health
- **ステータス**: ✅ 起動中

### フロントエンド
- **URL**: http://localhost:3000
- **フレームワーク**: Next.js 14
- **ステータス**: ✅ 起動中

---

## 📝 アプリケーションの使い方

### 1. アプリケーションにアクセス

ブラウザで以下のURLを開いてください：

```
http://localhost:3000
```

### 2. ユーザー登録

初めての場合は、ユーザー登録が必要です：

1. **登録ページにアクセス**
   - トップページの "Sign up" リンクをクリック
   - または直接 http://localhost:3000/register にアクセス

2. **登録情報を入力**
   - **Email**: 有効なメールアドレス形式
   - **Username**: 3文字以上
   - **Password**: 8文字以上
   - **Confirm Password**: パスワードを再入力

3. **"Sign up" ボタンをクリック**
   - 成功すると自動的にダッシュボードにリダイレクトされます
   - 成功メッセージが緑色のトースト通知で表示されます

### 3. ログイン

既にアカウントをお持ちの場合：

1. **ログインページにアクセス**
   - http://localhost:3000/login

2. **ログイン情報を入力**
   - **Email**: 登録したメールアドレス
   - **Password**: 登録したパスワード

3. **"Sign in" ボタンをクリック**
   - 成功するとダッシュボードに移動します

### 4. Todoの管理

#### Todoの作成
1. ダッシュボードの **"新しいToDoを作成"** ボタンをクリック
2. モーダルフォームが表示されます
3. 以下の情報を入力：
   - **Title** (必須): Todoのタイトル
   - **Description** (任意): 詳細な説明
   - **Category** (任意): カテゴリを選択
4. **送信** ボタンをクリック

#### Todoの完了/未完了切り替え
- Todo項目のチェックボックスをクリック
- 完了したTodoは視覚的に区別されます

#### Todoの編集
1. Todo項目の **編集** ボタンをクリック
2. フォームで情報を更新
3. **保存** をクリック

#### Todoの削除
1. Todo項目の **削除** ボタンをクリック
2. 確認ダイアログで **OK** をクリック

#### Todoのフィルタリング
- **全て/未完了/完了** のタブでフィルタ
- **カテゴリ** でフィルタ

### 5. カテゴリの管理

1. ヘッダーの **"カテゴリ管理"** ボタンをクリック
2. カテゴリ管理モーダルが開きます
3. 新しいカテゴリを作成：
   - **Name**: カテゴリ名（例：仕事、個人、趣味）
   - **Color**: カラーピッカーで色を選択
4. 既存のカテゴリを編集・削除

### 6. 統計情報

ダッシュボード上部に表示される統計カード：
- **合計**: 全Todoの数
- **完了**: 完了したTodoの数
- **未完了**: 未完了のTodoの数

---

## 🔧 API エンドポイント（開発者向け）

### 認証エンドポイント

#### ユーザー登録
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "TestPassword123!",
    "full_name": "Test User"
  }'
```

#### ログイン
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=TestPassword123!"
```

#### 現在のユーザー情報取得
```bash
TOKEN="your-access-token-here"
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

### Todo エンドポイント

#### 全Todo取得
```bash
curl -X GET "http://localhost:8000/api/v1/todos/?skip=0&limit=100" \
  -H "Authorization: Bearer $TOKEN"
```

#### Todo作成
```bash
curl -X POST http://localhost:8000/api/v1/todos/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "title": "新しいTodo",
    "description": "説明文",
    "completed": false
  }'
```

#### Todo更新
```bash
curl -X PUT http://localhost:8000/api/v1/todos/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "title": "更新されたタイトル",
    "completed": true
  }'
```

#### Todo削除
```bash
curl -X DELETE http://localhost:8000/api/v1/todos/1 \
  -H "Authorization: Bearer $TOKEN"
```

### インタラクティブAPIドキュメント

より簡単にAPIをテストするには、SwaggerUIを使用してください：

```
http://localhost:8000/docs
```

---

## 🛑 アプリケーションの停止

現在、バックグラウンドで2つのプロセスが実行されています：

### 方法1: プロセスIDで停止

```bash
# 実行中のプロセスを確認
lsof -ti:8000  # バックエンド
lsof -ti:3000  # フロントエンド

# プロセスを停止
kill $(lsof -ti:8000)  # バックエンド停止
kill $(lsof -ti:3000)  # フロントエンド停止
```

### 方法2: 全てのNode/Pythonプロセスを停止（注意）

```bash
# 注意: 他のアプリケーションも停止される可能性があります
pkill -f "next dev"
pkill -f "uvicorn"
```

---

## 📊 データベース

### データベースファイル
- **場所**: `backend/app.db`
- **タイプ**: SQLite
- **確認方法**:
  ```bash
  sqlite3 backend/app.db
  .tables
  .schema users
  .quit
  ```

### データベースのリセット

開発中にデータベースをリセットしたい場合：

```bash
# データベースファイルを削除
rm backend/app.db

# サーバーを再起動すると自動的に再作成されます
```

---

## 🐛 トラブルシューティング

### ポートが既に使用されている

**エラー**: `Address already in use`

**解決方法**:
```bash
# ポート8000を使用しているプロセスを確認
lsof -ti:8000

# プロセスを停止
kill -9 $(lsof -ti:8000)

# ポート3000も同様
kill -9 $(lsof -ti:3000)
```

### CORS エラー

**症状**: フロントエンドからAPIリクエストが失敗する

**確認**:
1. バックエンドの`.env`ファイルで`CORS_ORIGINS`を確認
2. `http://localhost:3000`が含まれていることを確認

**修正**:
```bash
# backend/.env
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### データベース接続エラー

**確認**:
1. `backend/app.db`が存在するか確認
2. バックエンドサーバーのログを確認

**修正**:
```bash
# バックエンドサーバーを再起動
# データベースが自動的に作成されます
```

### モジュールが見つからないエラー

**Python (Backend)**:
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

**Node.js (Frontend)**:
```bash
cd frontend
npm install
```

---

## 🔍 ログの確認

### バックエンドログ
バックエンドのコンソール出力で以下を確認できます：
- リクエストログ
- エラーメッセージ
- データベース操作

### フロントエンドログ
- **ブラウザの開発者ツール** → Console タブ
- ネットワークリクエストは Network タブで確認

---

## 📱 テスト用アカウント情報

テストのために以下のアカウントを作成できます：

```
Email: demo@example.com
Username: demouser
Password: DemoPassword123!
```

---

## ✨ 機能一覧

- ✅ ユーザー認証（登録・ログイン・ログアウト）
- ✅ Todo CRUD操作（作成・読取・更新・削除）
- ✅ カテゴリ管理
- ✅ Todoフィルタリング（完了/未完了、カテゴリ別）
- ✅ 統計情報表示
- ✅ トースト通知
- ✅ レスポンシブデザイン
- ✅ JWT認証
- ✅ バリデーション（クライアント・サーバー両側）

---

## 🎉 楽しんでください！

何か問題が発生した場合は、以下を確認してください：
1. 両方のサーバーが起動しているか
2. ポート8000と3000が利用可能か
3. 依存関係が全てインストールされているか

**Happy Coding!** 🚀
