Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = "C:\GitHub\scrabble"
rc = sh.Run("C:\GitHub\scrabble\docs\research\persistence\scheduled_tick.cmd", 0, True)
WScript.Quit rc
