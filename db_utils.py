import pandas as pd
from sqlalchemy import create_engine, text
import yaml
import os

class DBUtils:
    def __init__(self, config_path="config.yaml"):
        self.config = self._load_config(config_path)
        self.engine = self._create_engine()

    def _load_config(self, path):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Config file not found: {path}")
        with open(path, 'r') as f:
            return yaml.safe_load(f)

    def _create_engine(self):
        db_conf = self.config.get('database', {})
        adapter = db_conf.get('adapter', 'mysql') # 默认为 mysql

        if adapter == 'sqlite':
            db_path = db_conf.get('database', 'test.db')
            connection_string = f"sqlite:///{db_path}"
        else:
            user = db_conf.get('user')
            password = db_conf.get('password')
            host = db_conf.get('host')
            port = db_conf.get('port')
            database = db_conf.get('database')
            connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
            
        return create_engine(connection_string)

    def query_data(self, table_name, condition):
        """
        根据指定条件查询特定表的数据。
        返回一个 pandas DataFrame。
        """
        query = f"SELECT * FROM {table_name} WHERE {condition}"
        try:
            with self.engine.connect() as conn:
                df = pd.read_sql(text(query), conn)
            return df
        except Exception as e:
            print(f"查询表 {table_name} 时出错: {e}")
            return None

    def generate_insert_statements(self, table_name, df):
        """
        从 DataFrame 生成 INSERT SQL 语句。
        """
        if df is None or df.empty:
            return []

        statements = []
        for _, row in df.iterrows():
            columns = ', '.join(f"`{col}`" for col in row.index)
            
            values = []
            for val in row.values:
                if pd.isna(val):
                    values.append('NULL')
                elif isinstance(val, str):
                    # 对单引号进行基本转义
                    escaped_val = val.replace("'", "''")
                    values.append(f"'{escaped_val}'")
                elif isinstance(val, (int, float)):
                    values.append(str(val))
                else:
                    values.append(f"'{str(val)}'")
            
            values_str = ', '.join(values)
            sql = f"INSERT INTO `{table_name}` ({columns}) VALUES ({values_str});"
            statements.append(sql)
            
        return statements

    def get_table_schema(self, table_name):
        """
        获取 CREATE TABLE 语句或架构信息。
        这有助于 LLM 在需要时理解表结构。
        """
        try:
            with self.engine.connect() as conn:
                # 这是 MySQL 特有的
                result = conn.execute(text(f"SHOW CREATE TABLE {table_name}"))
                row = result.fetchone()
                if row:
                    return row[1] # 第二列通常包含 Create Table sql
        except Exception as e:
            print(f"获取 {table_name} 的架构时出错: {e}")
            return None
