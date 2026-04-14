import asyncio, sys, os
from dotenv import load_dotenv

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
load_dotenv(os.path.join(_ROOT, '.env'))
load_dotenv(os.path.join(_HERE, '.env'))

from browser_use import Agent

try:
    from browser_use import Browser, BrowserProfile as BrowserConfig
except ImportError:
    from browser_use import Browser, BrowserConfig

PANEL_URL = 'http://127.0.0.1:5000'
SYSTEM_PROMPT = f'''You are an IT support agent with access to a web-based IT Admin Panel at {PANEL_URL}.
Navigate like a human. No API shortcuts.
Pages:
- {PANEL_URL}/users        <- main page
- {PANEL_URL}/users/create <- create user
Tasks:
1. RESET PASSWORD: /users -> find user row -> click Reset Pwd
2. CREATE USER: /users/create -> fill Name,Email,Role,License -> click Create User
3. ASSIGN LICENSE: /users -> find user -> pick license dropdown -> click Assign
4. DISABLE/ENABLE: /users -> find user -> click Disable or Enable
5. CHECK EXISTS: /users -> scan email column
Confirm by reading the green flash message.'''

def make_llm():
    gemini_key = os.getenv('GEMINI_API_KEY','').strip()
    anthropic_key = os.getenv('ANTHROPIC_API_KEY','').strip()
    if gemini_key and gemini_key != 'your_gemini_key_here':
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            print('Using Google Gemini (free)')
            return ChatGoogleGenerativeAI(model='gemini-2.0-flash', google_api_key=gemini_key, temperature=0.0)
        except ImportError:
            print('Run: pip install langchain-google-genai'); sys.exit(1)
    if anthropic_key and anthropic_key != 'your_anthropic_api_key_here':
        from langchain_anthropic import ChatAnthropic
        print('Using Anthropic Claude')
        return ChatAnthropic(model='claude-opus-4-5', anthropic_api_key=anthropic_key, timeout=60)
    print('ERROR: No API key in .env! Add GEMINI_API_KEY=...'); sys.exit(1)

def make_browser():
    try:
        return Browser(browser_profile=BrowserConfig(headless=False, disable_security=True))
    except Exception:
        try:
            return Browser(config=BrowserConfig(headless=False, disable_security=True))
        except Exception:
            return Browser()

async def run_agent(task):
    print(f'\n{"="*60}\nTask: {task}\n{"="*60}\n')
    llm = make_llm()
    browser = make_browser()
    agent = Agent(task=f'{SYSTEM_PROMPT}\n\n--- YOUR TASK ---\n{task}', llm=llm, browser=browser, max_actions_per_step=10)
    try:
        result = await agent.run(max_steps=25)
        print(f'\nDone!\n')
        return result
    except Exception as e:
        print(f'Agent error: {e}'); raise
    finally:
        try: await browser.close()
        except: pass

def main():
    if len(sys.argv) < 2:
        print('Usage: python agent/it_agent.py "<task>"'); sys.exit(1)
    asyncio.run(run_agent(' '.join(sys.argv[1:])))

if __name__ == '__main__':
    main()
