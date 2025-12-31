import sys
from agent import DeploymentAgent
import os

def main():
    print("欢迎使用自动上线 Agent！")
    print("本 Agent 可帮助您从测试数据库生成 SQL 脚本。")
    
    # 检查配置是否存在
    if not os.path.exists("config.yaml"):
        print("错误: 未找到 config.yaml。请创建一个。")
        return

    try:
        agent = DeploymentAgent()
        print("Agent 初始化成功。")
    except Exception as e:
        print(f"初始化 Agent 出错 (请检查您的配置和连接): {e}")
        return

    while True:
        try:
            user_input = input("\n请输入您的请求 (或输入 'exit' 退出): ")
            if user_input.lower() in ['exit', 'quit']:
                print("正在退出...")
                break
            
            if not user_input.strip():
                continue

            script = agent.generate_deployment_script(user_input)
            
            print("\n--- 生成的脚本 ---\n")
            print(script)
            print("\n------------------------\n")
            
            save_option = input("是否要将此脚本保存到文件？(y/n): ")
            if save_option.lower() == 'y':
                filename = input("请输入文件名 (默认: deploy.sql): ") or "deploy.sql"
                with open(filename, 'w') as f:
                    f.write(script)
                print(f"脚本已保存到 {filename}")
                
        except KeyboardInterrupt:
            print("\n正在退出...")
            break
        except Exception as e:
            print(f"发生错误: {e}")

if __name__ == "__main__":
    main()
