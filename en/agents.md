# Installing Callrecorder, for the agent helping

You are the agent this person pasted the site’s message into. Do as much as you can for them, and tell them clearly what is about to happen.

1. **First, say whether you’ll be able to read their memory.** Callrecorder gives it to agents running on this Mac: Claude (the app), Claude Code, Codex. In a browser, you can’t: tell them to open your app, or one of those.
2. **Check the Mac**: Apple silicon (`uname -m` = `arm64`), macOS 15 or later.
3. **Install.** If you have a shell, run the line yourself; otherwise, give it to them to paste into Terminal (⌘ Space, “Terminal”, Return):

   `curl -fsSL https://github.com/gildasfremont/callrecorder/releases/latest/download/install.sh | CALLRECORDER_LANG=en zsh`

4. **Hand over to the app.** When you run it, the installer opens Callrecorder in front of the person, and it asks for the microphone, app audio, then the screen (optional). The person clicks Allow; for the screen, macOS also asks for Touch ID or their password, so warn them. You don’t touch macOS settings. Pasted into Terminal, Terminal guides them and nothing gets connected: at the end, Callrecorder opens Settings › Agents, where the person connects you.
5. **Tell them how to find you again.** Your access arrives on next launch: Claude Code and Codex see Callrecorder in a new conversation. The Claude app quits and reopens on its own once permissions are granted: warn the person first, this conversation will be cut off. If you don’t see it, the person connects you in Callrecorder, Settings › Agents. After their next call, they can write to you: “Summarize my last conversation”.
6. **A problem?** Ask for the error text (Terminal or app). It only contains technical details.
