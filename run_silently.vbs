Set WshShell = CreateObject("WScript.Shell")
Set FSO = CreateObject("Scripting.FileSystemObject")
' Dynamically find the folder where this VBS script is located
ScriptDir = FSO.GetParentFolderName(WScript.ScriptFullName)
' Run the batch file hidden (0) and without waiting (false)
WshShell.Run "cmd.exe /c """ & ScriptDir & "\Start_Folder_Watcher.bat""", 0, false
