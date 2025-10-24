"""
typeagent_py ユーティリティモジュール
実用的なヘルパークラスと関数
"""

import os
import json
import csv
from datetime import datetime
from typing import List, Dict, Tuple, Optional, Any
from pathlib import Path
from typeagent import create_conversation
from typeagent.transcripts.transcript import TranscriptMessage, TranscriptMessageMeta


class ConversationImporter:
    """様々な形式からの会話データインポーター"""
    
    @staticmethod
    def from_json(file_path: str) -> List[Tuple[str, str]]:
        """
        JSONファイルから会話データをインポート
        
        形式例:
        [
            {"speaker": "Alice", "text": "こんにちは"},
            {"speaker": "Bob", "text": "やあ"}
        ]
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return [(item['speaker'], item['text']) for item in data]
    
    @staticmethod
    def from_csv(file_path: str) -> List[Tuple[str, str]]:
        """
        CSVファイルから会話データをインポート
        
        形式例:
        speaker,text
        Alice,こんにちは
        Bob,やあ
        """
        dialog = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                dialog.append((row['speaker'], row['text']))
        
        return dialog
    
    @staticmethod
    def from_text(file_path: str, separator: str = ':') -> List[Tuple[str, str]]:
        """
        テキストファイルから会話データをインポート
        
        形式例:
        Alice: こんにちは
        Bob: やあ
        """
        dialog = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                parts = line.split(separator, 1)
                if len(parts) == 2:
                    speaker, text = parts
                    dialog.append((speaker.strip(), text.strip()))
        
        return dialog
    
    @staticmethod
    def from_dict_list(data: List[Dict[str, str]]) -> List[Tuple[str, str]]:
        """
        辞書のリストから会話データをインポート
        """
        return [(item['speaker'], item['text']) for item in data]


class ConversationExporter:
    """会話データのエクスポーター"""
    
    @staticmethod
    def to_json(dialog: List[Tuple[str, str]], file_path: str):
        """JSONファイルにエクスポート"""
        data = [
            {"speaker": speaker, "text": text}
            for speaker, text in dialog
        ]
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def to_csv(dialog: List[Tuple[str, str]], file_path: str):
        """CSVファイルにエクスポート"""
        with open(file_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['speaker', 'text'])
            writer.writerows(dialog)
    
    @staticmethod
    def to_text(dialog: List[Tuple[str, str]], file_path: str, separator: str = ':'):
        """テキストファイルにエクスポート"""
        with open(file_path, 'w', encoding='utf-8') as f:
            for speaker, text in dialog:
                f.write(f"{speaker}{separator} {text}\n")


class EnhancedRAGManager:
    """拡張RAGマネージャー（ロギング、統計、バッチ処理付き）"""
    
    def __init__(self, db_path: str = "memory.db", log_queries: bool = True):
        """
        初期化
        
        Args:
            db_path: データベースファイルのパス
            log_queries: クエリのログを取るかどうか
        """
        self.db_path = db_path
        self.conv = None
        self.log_queries = log_queries
        self.query_log: List[Dict[str, Any]] = []
        self.message_count = 0
        
    async def initialize(self):
        """データベースを初期化"""
        self.conv = await create_conversation(self.db_path, TranscriptMessage)
        print(f"✓ データベース '{self.db_path}' を初期化しました")
        
    async def add_dialog_from_file(self, file_path: str, file_format: str = 'auto'):
        """
        ファイルから会話データを追加
        
        Args:
            file_path: ファイルパス
            file_format: 'auto', 'json', 'csv', 'text'
        """
        if file_format == 'auto':
            ext = Path(file_path).suffix.lower()
            format_map = {'.json': 'json', '.csv': 'csv', '.txt': 'text'}
            file_format = format_map.get(ext, 'text')
        
        if file_format == 'json':
            dialog = ConversationImporter.from_json(file_path)
        elif file_format == 'csv':
            dialog = ConversationImporter.from_csv(file_path)
        elif file_format == 'text':
            dialog = ConversationImporter.from_text(file_path)
        else:
            raise ValueError(f"サポートされていない形式: {file_format}")
        
        await self.add_dialog(dialog)
        
    async def add_dialog(self, dialog: List[Tuple[str, str]]):
        """会話データを追加"""
        msgs = [
            TranscriptMessage(
                text_chunks=[utterance],
                metadata=TranscriptMessageMeta(speaker=speaker)
            )
            for speaker, utterance in dialog
        ]
        
        await self.conv.add_messages_with_indexing(msgs)
        self.message_count += len(msgs)
        print(f"✓ {len(msgs)} 件のメッセージをインデックス化しました（累計: {self.message_count}件）")
        
    async def query(self, question: str) -> str:
        """
        質問を実行（ログ記録付き）
        
        Args:
            question: 質問文
            
        Returns:
            回答文
        """
        if self.conv is None:
            raise RuntimeError("先に initialize() を実行してください")
        
        start_time = datetime.now()
        answer = await self.conv.query(question)
        end_time = datetime.now()
        
        if self.log_queries:
            self.query_log.append({
                'timestamp': start_time.isoformat(),
                'question': question,
                'answer': answer,
                'duration_ms': (end_time - start_time).total_seconds() * 1000
            })
        
        return answer
    
    async def batch_query(self, questions: List[str], verbose: bool = True) -> List[Dict[str, str]]:
        """
        複数の質問を一括実行
        
        Args:
            questions: 質問のリスト
            verbose: 結果を表示するかどうか
            
        Returns:
            質問と回答のリスト
        """
        results = []
        
        if verbose:
            print("\n" + "="*60)
            print("質問と回答")
            print("="*60)
        
        for i, question in enumerate(questions, 1):
            answer = await self.query(question)
            results.append({'question': question, 'answer': answer})
            
            if verbose:
                print(f"\nQ{i}: {question}")
                print(f"A{i}: {answer}")
        
        if verbose:
            print("\n" + "="*60)
        
        return results
    
    def save_query_log(self, file_path: str = "query_log.json"):
        """クエリログをファイルに保存"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(self.query_log, f, ensure_ascii=False, indent=2)
        
        print(f"✓ クエリログを保存しました: {file_path}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """統計情報を取得"""
        if not self.query_log:
            return {
                'total_messages': self.message_count,
                'total_queries': 0,
                'avg_response_time_ms': 0
            }
        
        total_duration = sum(log['duration_ms'] for log in self.query_log)
        
        return {
            'total_messages': self.message_count,
            'total_queries': len(self.query_log),
            'avg_response_time_ms': total_duration / len(self.query_log),
            'min_response_time_ms': min(log['duration_ms'] for log in self.query_log),
            'max_response_time_ms': max(log['duration_ms'] for log in self.query_log)
        }
    
    def print_statistics(self):
        """統計情報を表示"""
        stats = self.get_statistics()
        
        print("\n" + "="*60)
        print("統計情報")
        print("="*60)
        print(f"総メッセージ数: {stats['total_messages']}")
        print(f"総クエリ数: {stats['total_queries']}")
        
        if stats['total_queries'] > 0:
            print(f"平均応答時間: {stats['avg_response_time_ms']:.2f} ms")
            print(f"最小応答時間: {stats['min_response_time_ms']:.2f} ms")
            print(f"最大応答時間: {stats['max_response_time_ms']:.2f} ms")
        
        print("="*60 + "\n")


class InteractiveRAGSession:
    """対話型RAGセッション"""
    
    def __init__(self, rag_manager: EnhancedRAGManager):
        """
        初期化
        
        Args:
            rag_manager: RAGマネージャーインスタンス
        """
        self.rag = rag_manager
        
    async def start(self):
        """対話セッションを開始"""
        print("\n" + "="*60)
        print("対話型RAGセッション")
        print("="*60)
        print("質問を入力してください（終了: 'exit', 'quit', 'q'）")
        print("統計表示: 'stats'")
        print("ログ保存: 'save'")
        print("="*60 + "\n")
        
        while True:
            try:
                question = input("\nQ: ").strip()
                
                if not question:
                    continue
                
                if question.lower() in ['exit', 'quit', 'q']:
                    print("\nセッションを終了します")
                    break
                
                if question.lower() == 'stats':
                    self.rag.print_statistics()
                    continue
                
                if question.lower() == 'save':
                    self.rag.save_query_log()
                    continue
                
                answer = await self.rag.query(question)
                print(f"A: {answer}")
                
            except KeyboardInterrupt:
                print("\n\nセッションを終了します")
                break
            except Exception as e:
                print(f"\nエラー: {e}")


# ========================================
# サンプルデータジェネレーター
# ========================================
class SampleDataGenerator:
    """サンプルデータ生成ユーティリティ"""
    
    @staticmethod
    def generate_meeting_minutes(num_items: int = 5) -> List[Tuple[str, str]]:
        """会議議事録のサンプルデータを生成"""
        topics = [
            "売上目標", "マーケティング施策", "製品ローンチ",
            "予算承認", "次回ミーティング", "人事異動",
            "システム導入", "研修計画", "顧客対応"
        ]
        
        speakers = ["山田部長", "佐藤課長", "鈴木", "田中", "高橋"]
        
        dialog = []
        for i in range(min(num_items, len(topics))):
            speaker = speakers[i % len(speakers)]
            topic = topics[i]
            text = f"{topic}について報告します。詳細は後日共有します。"
            dialog.append((speaker, text))
        
        return dialog
    
    @staticmethod
    def generate_customer_support(num_items: int = 5) -> List[Tuple[str, str]]:
        """カスタマーサポート履歴のサンプルデータを生成"""
        issues = [
            "ログインできません",
            "注文の配送状況を教えてください",
            "返品したいです",
            "請求金額が間違っています",
            "アカウントの変更方法を教えてください"
        ]
        
        dialog = []
        for i in range(min(num_items, len(issues))):
            dialog.append((f"顧客{chr(65+i)}", issues[i]))
            dialog.append(("サポート担当", f"{issues[i]}の件について対応いたします。"))
        
        return dialog


# ========================================
# 使用例
# ========================================
async def example_usage():
    """拡張RAGマネージャーの使用例"""
    
    # 環境変数の設定
    if "OPENAI_API_KEY" not in os.environ:
        print("OPENAI_API_KEY が設定されていません")
        return
    
    os.environ["OPENAI_MODEL"] = "gpt-4o-mini"
    
    # 拡張RAGマネージャーの初期化
    rag = EnhancedRAGManager("enhanced_example.db")
    await rag.initialize()
    
    # サンプルデータの生成と追加
    print("\n1. サンプルデータの生成")
    meeting_data = SampleDataGenerator.generate_meeting_minutes(5)
    await rag.add_dialog(meeting_data)
    
    # JSONファイルからのインポート例（ファイルが存在する場合）
    # await rag.add_dialog_from_file("sample_dialog.json")
    
    # バッチクエリの実行
    print("\n2. バッチクエリの実行")
    questions = [
        "売上目標について誰が報告した？",
        "マーケティング施策について何が言われた？",
        "次回ミーティングについて言及された？"
    ]
    
    results = await rag.batch_query(questions)
    
    # 統計情報の表示
    print("\n3. 統計情報")
    rag.print_statistics()
    
    # クエリログの保存
    rag.save_query_log("example_query_log.json")
    
    # 対話セッションの開始（オプション）
    # session = InteractiveRAGSession(rag)
    # await session.start()


if __name__ == "__main__":
    import asyncio
    asyncio.run(example_usage())
