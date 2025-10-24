"""
typeagent_py テンプレートスクリプト
Structured RAGの基本的な実装例

必要なライブラリ:
pip install typeagent==0.3.0
"""

import os
import asyncio
from typing import List, Tuple
from typeagent import create_conversation
from typeagent.transcripts.transcript import TranscriptMessage, TranscriptMessageMeta


class StructuredRAGManager:
    """Structured RAGを管理するクラス"""
    
    def __init__(self, db_path: str = "memory.db"):
        """
        初期化
        
        Args:
            db_path: データベースファイルのパス
        """
        self.db_path = db_path
        self.conv = None
        
    async def initialize(self):
        """会話データベースを初期化"""
        self.conv = await create_conversation(self.db_path, TranscriptMessage)
        print(f"データベース '{self.db_path}' を初期化しました")
        
    async def add_dialog(self, dialog: List[Tuple[str, str]]):
        """
        会話データを追加
        
        Args:
            dialog: (話者名, 発言内容) のタプルのリスト
        """
        msgs = [
            TranscriptMessage(
                text_chunks=[utterance],
                metadata=TranscriptMessageMeta(speaker=speaker)
            )
            for speaker, utterance in dialog
        ]
        
        await self.conv.add_messages_with_indexing(msgs)
        print(f"{len(msgs)} 件のメッセージをインデックス化しました")
        
    async def query(self, question: str) -> str:
        """
        質問を実行
        
        Args:
            question: 質問文
            
        Returns:
            回答文
        """
        if self.conv is None:
            raise RuntimeError("先に initialize() を実行してください")
            
        answer = await self.conv.query(question)
        return answer
    
    async def batch_query(self, questions: List[str]):
        """
        複数の質問を一括実行
        
        Args:
            questions: 質問のリスト
        """
        print("\n--- 質問と回答 ---")
        for i, question in enumerate(questions, 1):
            answer = await self.query(question)
            print(f"\nQ{i}: {question}")
            print(f"A{i}: {answer}")


# ========================================
# サンプル1: 基本的な使用例
# ========================================
async def sample_basic():
    """基本的な使用例"""
    print("=== サンプル1: 基本的な使用例 ===\n")
    
    # 環境変数の設定（事前にOPENAI_API_KEYを設定しておく）
    # os.environ["OPENAI_API_KEY"] = "your-api-key-here"
    os.environ["OPENAI_MODEL"] = "gpt-4o-mini"
    
    # RAGマネージャーの初期化
    rag = StructuredRAGManager("basic_sample.db")
    await rag.initialize()
    
    # 会話データの追加
    dialog = [
        ("Alice", "昨日はPythonのRAGについて話したね。"),
        ("Bob", "そうそう。Structured RAGは検索精度が高いらしい。"),
        ("Alice", "今日はtypeagent_pyの実装を試す予定。"),
        ("Bob", "来週はプレゼンの準備。トピックはLLMの応用技術。")
    ]
    
    await rag.add_dialog(dialog)
    
    # 質問の実行
    questions = [
        "昨日何について話した？",
        "今日の予定は？",
        "来週のプレゼンのトピックは？",
        "実装を試すのは誰？"
    ]
    
    await rag.batch_query(questions)


# ========================================
# サンプル2: 会議議事録の管理
# ========================================
async def sample_meeting_minutes():
    """会議議事録の管理例"""
    print("\n\n=== サンプル2: 会議議事録の管理 ===\n")
    
    os.environ["OPENAI_MODEL"] = "gpt-4o-mini"
    
    rag = StructuredRAGManager("meeting_minutes.db")
    await rag.initialize()
    
    # 会議の議事録データ
    meeting_dialog = [
        ("山田部長", "今月の売上目標は前月比120%です。"),
        ("佐藤課長", "マーケティング施策として、SNS広告を強化します。"),
        ("鈴木", "新製品のローンチは来月15日を予定しています。"),
        ("山田部長", "予算は500万円で承認します。"),
        ("佐藤課長", "次回のミーティングは来週月曜日の10時からです。"),
    ]
    
    await rag.add_dialog(meeting_dialog)
    
    # 議事録に関する質問
    questions = [
        "今月の売上目標は？",
        "マーケティング施策は？",
        "新製品のローンチ日は？",
        "承認された予算額は？",
        "次回のミーティングはいつ？"
    ]
    
    await rag.batch_query(questions)


# ========================================
# サンプル3: プロジェクト管理
# ========================================
async def sample_project_management():
    """プロジェクト管理の例"""
    print("\n\n=== サンプル3: プロジェクト管理 ===\n")
    
    os.environ["OPENAI_MODEL"] = "gpt-4o-mini"
    
    rag = StructuredRAGManager("project_management.db")
    await rag.initialize()
    
    # プロジェクト関連の会話
    project_dialog = [
        ("PM田中", "プロジェクトXの期限は3月末日です。"),
        ("開発リーダー伊藤", "フロントエンド開発は80%完了しています。"),
        ("開発リーダー伊藤", "バックエンドAPIは来週完成予定です。"),
        ("QA担当高橋", "テスト開始は2月20日からです。"),
        ("PM田中", "クライアントへの中間報告は2月15日に実施します。"),
        ("デザイナー渡辺", "UIデザインの最終版は明日提出します。"),
    ]
    
    await rag.add_dialog(project_dialog)
    
    # プロジェクトに関する質問
    questions = [
        "プロジェクトXの期限は？",
        "フロントエンド開発の進捗は？",
        "バックエンドAPIはいつ完成する？",
        "テストはいつから始まる？",
        "クライアント報告の予定は？",
        "UIデザインはいつ提出される？",
        "開発リーダーは誰？"
    ]
    
    await rag.batch_query(questions)


# ========================================
# サンプル4: カスタマーサポート履歴
# ========================================
async def sample_customer_support():
    """カスタマーサポート履歴の管理例"""
    print("\n\n=== サンプル4: カスタマーサポート履歴 ===\n")
    
    os.environ["OPENAI_MODEL"] = "gpt-4o-mini"
    
    rag = StructuredRAGManager("customer_support.db")
    await rag.initialize()
    
    # サポート履歴
    support_dialog = [
        ("顧客A", "ログインできません。パスワードをリセットしたいです。"),
        ("サポート佐々木", "パスワードリセットのリンクをメールで送信しました。"),
        ("顧客A", "メールが届きません。"),
        ("サポート佐々木", "迷惑メールフォルダをご確認ください。10分以内に届くはずです。"),
        ("顧客B", "注文番号12345の配送状況を教えてください。"),
        ("サポート鈴木", "現在配送中です。明日の午前中に到着予定です。"),
        ("顧客C", "製品の返品方法を教えてください。"),
        ("サポート田中", "返品フォームをご記入の上、着払いで発送してください。"),
    ]
    
    await rag.add_dialog(support_dialog)
    
    # サポート履歴に関する質問
    questions = [
        "顧客Aの問題は何？",
        "パスワードリセットの対応は？",
        "注文番号12345の配送状況は？",
        "返品方法を案内したのは誰？",
        "顧客Bの問い合わせ内容は？"
    ]
    
    await rag.batch_query(questions)


# ========================================
# メイン実行関数
# ========================================
async def main():
    """すべてのサンプルを実行"""
    
    # 環境変数のチェック
    if "OPENAI_API_KEY" not in os.environ:
        print("警告: OPENAI_API_KEY が設定されていません")
        print("以下のように設定してください:")
        print('  export OPENAI_API_KEY="your-api-key-here"')
        print("\nまたはスクリプト内で直接設定:")
        print('  os.environ["OPENAI_API_KEY"] = "your-api-key-here"')
        return
    
    # 各サンプルの実行
    try:
        await sample_basic()
        await sample_meeting_minutes()
        await sample_project_management()
        await sample_customer_support()
        
        print("\n\n=== すべてのサンプルが完了しました ===")
        
    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # 非同期実行
    asyncio.run(main())
