import hexchat
import io
import os
import re

__module_name__ = "KickBan"
__module_version__ = "1.0"
__module_description__ = "Provides a way to kick and ban a user in one motion with an optional reason.  The AKick features in here probably require Libera.  They definitely require a recent ATHEME version.  Much of this script won't work elsewhere.  The list of channels for which AKick is assumed are saved in a file in your preferences."

class Cmd:
		def __init__(self, strName : str, strHelp : str, handler):
			self.strName = strName
			self.strHelp = strHelp
			self.handler = handler

setstrAKickChans = set()

strAKickChansFileName = os.path.join(hexchat.get_info("configdir"), "AKick Channels.txt")
if os.path.exists(strAKickChansFileName):
	with open(strAKickChansFileName, "rt", encoding="UTF-8") as fileAKickChans:
		for strCurLine in fileAKickChans.readlines():
			setstrAKickChans.add(strCurLine)

def writeSettingsFile():
	try:
		with open(strAKickChansFileName, "w+t", encoding="UTF-8") as fileEmojiChars:
			for strCurChan in setstrAKickChans:
				fileEmojiChars.write(strCurChan)
	except:
		hexchat.emit_print("Fail", None, "AKick Update was unable to update its settings file")

reExpireTester = re.compile(r'^(?P<number>\d+?)(?P<UOM>[hdw])$')

def getCorrectedChanName(strProvidedChanName : str = None):
	return strProvidedChanName if strProvidedChanName and strProvidedChanName.startswith('#') else f"#{strProvidedChanName}" if strProvidedChanName else hexchat.get_info('channel')

def onKickBanCmd(word, word_eol, userdata):
	print(word)
	iCurWord = 1
	strBanType = None
	bAKick = None
	strUserName = None
	strMask = None
	strReason = None
	strPrivateNote = None
	strExpiresWhen = None
	bProcessingReason = False
	while iCurWord < len(word):
		strCurWordForMatching = word[iCurWord].casefold()
		if strCurWordForMatching == '-bantype' and len(word) > iCurWord + 1:
			strBanType = word[iCurWord + 1]
			iCurWord += 1

			bProcessingReason = False
		elif strCurWordForMatching == '-akick':
			bAKick = word[iCurWord + 1] == 'true' if len(word) > iCurWord + 1 else True
			if len(word) > iCurWord + 1 and word[iCurWord].casefold in set('true', 'false'):
				iCurWord += 1

			bProcessingReason = False
		elif strCurWordForMatching == '-expires':
			if len(word) > iCurWord + 1 and reExpireTester.prefixmatch(word[iCurWord + 1]):
				strExpiresWhen = word[iCurWord + 1]
				iCurWord += 1

			bProcessingReason = False
		elif strCurWordForMatching == '-private':
			if len(word) > -iCurWord + 1:
				strPrivateNote = word[iCurWord]
				iCurWord += 1
				while len(word) > iCurWord + 1:
					strPrivateNote += word[iCurWord]
					iCurWord += 1

			bProcessingReason = False
		elif not strUserName:
			strMask, strUserName = word[iCurWord].partition('|')[0:3:2]
			if strMask == '':
				strMask = strUserName
		elif not strReason:
			strReason = word[iCurWord]
			bProcessingReason = True
		elif bProcessingReason:
			strReason += word[iCurWord]

		iCurWord += 1

		if bAKick == None:
			bAKick = getCorrectedChanName() in setstrAKickChans

		if bAKick:
			if strReason:
				if strPrivateNote:
					if strExpiresWhen:
						hexchat.command(f"chanserv AKICK {getCorrectedChanName()} add {strMask} {strReason} | {strPrivateNote} !T {strExpiresWhen}")
					else:
						hexchat.command(f"chanserv AKICK {getCorrectedChanName()} add {strMask} {strReason} | {strPrivateNote}")
				elif strExpiresWhen:
					hexchat.command(f"chanserv AKICK {getCorrectedChanName()} add {strMask} {strReason} !T {strExpiresWhen}")
				else:
					hexchat.command(f"chanserv AKICK {getCorrectedChanName()} add {strMask} {strReason}")
			elif strPrivateNote:
				if strExpiresWhen:
					hexchat.command(f"chanserv AKICK {getCorrectedChanName()} add {strMask} | {strPrivateNote} !T {strExpiresWhen}")
				else:
						hexchat.command(f"chanserv AKICK {getCorrectedChanName()} add {strMask} | {strPrivateNote}")
			elif strExpiresWhen:
				hexchat.command(f"chanserv AKICK {getCorrectedChanName()} add {strMask} !T {strExpiresWhen}")
			else:
				hexchat.command(f"chanserv AKICK {getCorrectedChanName()} add {strMask}")
		else:
			if strBanType:
				hexchat.command(f"ban {strMask} {strBanType}")
			else:
				hexchat.command(f"ban {strMask}")
			if strReason:
				hexchat.command(f"kick {strUserName} {strReason}")
			else:
				hexchat.command(f"kick {strUserName}")

cmdKickBan = Cmd("AKickBan", "Usage: /AKickBan <username-or-mask> [Reason] [-bantype <typeofban>] [-akick [(true|false)]] [-private <private-notes>] [-expires <expires-when>]\n\nKicks the user and bans them.  If a reason is passed, adds that to the kick command or to the command that adds to the AKICK list.  If a ban type is passed, that's relayed to the ban command.  If -akick is passed followed by \"false\", the command attempts to use /ban.  If \"-akick\" is by itself or followed by \"true\", the command attempts to set the ban with ChanServ's AKICK.  The various parameters can appear in any order, but if in processing a reason or the value for -private, it sees any word starting with a '-', it concludes the string has ended.  Also, if the user name wasn't set and it sees a word when it doesn't need the value for a parameter, it assumes that's <username-or-mask>.  After that, until it sees any parameter after <username-or-mask>, it assumes that's part of the reason.  During processing of -private, any word begining with '-' terminates the value for -private.  If <username-or-mask> has a pipe ('|') in it, the part before the pipe is used for the ban and the part after used for the kick.  When using the pipe, use the mask for the first part and the nick for the second.  So \"*!*foo@bar.com|bar\".  If you specify a mask, the ban type might be ignored by the server.  With AKICK, the pipe is ignored and only the mask used.  The expiration and private parameters are ignored if AKICK isn't active.  Values for -expires must be in the form of a number followed by either 'h', 'd', or 'w' with no spaces.  If -akick isn't present, the command chooses whether or not to use AKICK based on the current channel.  Specify \"-akick false\" to force use of /ban.  Use /UpdateAKickChanList to change which channels default to using AKICK.  This command assumes /ban if nothing else is specified.  The ChanServ documentation for AKICK states private notes aren't shown publicly but only when AKICK entries are listed.  Use -private to provide that.  -private and -expires are ignored if AKICK isn't active.", onKickBanCmd)

def onUpdateAKickChanList(word, word_eol, userdata):
	if len(word) == 0:
		hexchat.prnt(strUpdateAKickChanListHelp)
		return
	
	strCorrectedChanName = getCorrectedChanName(word[2] if len(word) > 2 else None)

	strCurWordForMatching = word[1].casefold()
	if strCurWordForMatching == 'add':
		setstrAKickChans.add(strCorrectedChanName)
		hexchat.prnt(f"Added \"{strCorrectedChanName}\" to the AKICK list")
		writeSettingsFile()
	elif strCurWordForMatching in ['del', 'delete']:
		setstrAKickChans.remove(strCorrectedChanName)
		hexchat.prnt(f"Removed \"{strCorrectedChanName}\" from the AKICK list")
		writeSettingsFile()
	elif strCurWordForMatching == 'list':
		hexchat.prnt(','.join(str(strCurEntry) for strCurEntry in setstrAKickChans))
	else:
		hexchat.prnt(strUpdateAKickChanListHelp)

cmdUpdateAKickChanList = Cmd("UpdateAKickChanList", "Usage: /UpdateAKickChanList ((add|del) [<channel-name>]|list)\nConsists of 3 subcommands.  \"Add\" adds the specified channel.  \"Del\" removes it.  \"List\" lists the specified channels.  If the channel name isn't present, the name of the current channel is used if a channel tab is selected.  If you omit a '#' from the start of the channel name, one will be added to the value.  So \"name\" would be treated as \"#name\".", onUpdateAKickChanList)

def onListBans(word, word_eol, userdata):
	strChanName = getCorrectedChanName()
	hexchat.command(f"chanserv AKICK {strChanName} LIST" if strChanName in setstrAKickChans else "ban")

cmdListBans = Cmd("ListBans", "Usage: /ListBans\nThis lists all bans.  If this is an AKick channel, /ChanServ AKICK list is used.  Otherwise, this is a synonym for /ban.", onListBans)

def onDelBan(word, word_eol, userdata):
	if len(word) < 2:
		hexchat.prnt(strDelBanHelp)
		return

	strChanName = getCorrectedChanName()
	hexchat.command(f"chanserv AKICK {strChanName} DEL {word[1]}" if strChanName in setstrAKickChans else f"unban {word[1]}")

cmdDelBan = Cmd("DelBan", "Usage: /DelBan <username-or-mask>\nRemoves the specified ban.  Unlike with /KickBan, AKICK is always used with AKICK channels and /unban with other channels.  Also, the value passed must be either a name or mask.  You can't combine them here.", onDelBan)

hexchat.hook_command(cmdKickBan.strName, cmdKickBan.handler, help = cmdKickBan.strHelp)
hexchat.hook_command(cmdUpdateAKickChanList.strName, cmdUpdateAKickChanList.handler, help = cmdUpdateAKickChanList.strHelp)
hexchat.hook_command(cmdListBans.strName, cmdListBans.handler, help = cmdListBans.strHelp)
hexchat.hook_command(cmdDelBan.strName, cmdDelBan.handler, help = cmdDelBan.strHelp)

hexchat.prnt("KickBan.py has been loaded")
