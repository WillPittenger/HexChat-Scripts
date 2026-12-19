# HexChat-Scripts
These are Python 3.8.x scripts for HexChat.  The only script currently present adds support for kick/bans in one command.  It can map kick/bans to either Libera's AKICK list in ChanServ or to `/ban` and `/unban`.  See the KickBan.py file.

## Usage of KickBan.py
KickBan.py provides several commands as listed below.  The script is only intended to be used with Libera, but may work elsewhere too if ATHEME is the network's ChanServ provider.  The commands are listed below.  Note the script maintains a file in your profile storing which channels the command defaults to AKICK and witch it tries to use `/ban` or `/unban`.  Currently, very little of this script is tested.  Use with caution.

### /KickBan
Usage: `/KickBan <username-or-mask> [Reason] [-bantype <typeofban>] [-akick (true|false)] [-private <private-notes>] [-expires <expires-when>]`

Kicks the user and bans them.  If a reason is passed, adds that to the kick command or to the command that adds to the AKICK list.  If a ban type is passed, that's relayed to the ban command.  If `-akick` is passed followed by `false`, the command attempts to use `/ban`.  If `-akick` is by itself or followed by `true`, the command attempts to set the ban with ChanServ's AKICK.  The various parameters can appear in any order, but if in processing a reason or the value for -private, it sees any word starting with a `'-'`, it concludes the string has ended.  Also, if the user name wasn't set and it sees a word when it doesn't need the value for a parameter, it assumes that's `<username-or-mask>`.  After that, until it sees any parameter after `<username-or-mask>`, it assumes that's part of the reason.  During processing of `-private`, any word begining with `'-'` terminates the value for `-private`.  If `<username-or-mask>` has a pipe (`'|'`) in it, the part before the pipe is used for the ban and the part after used for the kick.  When using the pipe, use the mask for the first part and the nick for the second.  So `""*!*foo@bar.com|bar""`.  If you specify a mask, the ban type might be ignored by the server.  With AKICK, the pipe is ignored and only the mask used.  The expiration and private parameters are ignored if AKICK isn't active.  Values for `-expires` must be in the form of a number followed by either `'h'`, `'d'`, or `'w'` with no spaces.  If `-akick` isn't present, the command chooses whether or not to use AKICK based on the current channel.  Specify `""-akick false""` to force use of `/ban`.  Use `/UpdateAKickChanList` to change which channels default to using AKICK.  This command assumes `/ban` if nothing else is specified.  The ChanServ documentation for AKICK states private notes aren't shown publicly but only when AKICK entries are listed.  Use `-private` to provide that.  `-private` and `-expires` are ignored if AKICK isn't active.

#### Samples
| Sample | What it does |
|----|----|
| `/KickBan -bantype 3 troll` | Kicks and bans the user with no reason.  Ban type 3 is used. |
| `/KickBan troll Go Away` | Kicks and bans the user with a reason using the default ban type.  AKICK might be used if set.|
| `/KickBan troll -private Ask me` | Kicks and bans the user with a private note.  AKICK is might or might not be used.  `-private` would be ignored if the command doesn't use AKICK. |
| `/KickBan troll -expires 3w` | Kicks and bans the user.  If AKICK is used, the ban expires in 3 weeks. |
| `/KickBan troll Go Away -AKick -expires 3w -private See me` | Kicks and bans the user with AKICK.  The ban expires.  Both a reason and a private note are given. |

### /UpdateAKickChanList
Usage: `/UpdateAKickChanList ((add|del) [<channel-name>]|list)`

Consists of 3 subcommands.  `Add` adds the specified channel.  `Del` or `Delete` removes it.  `List` lists the specified channels.  If the channel name isn't present, the name of the current channel is used if a channel tab is selected.  If you omit a `'#'` from the start of the channel name, one will be added to the value.  So `"name"` would be treated as `"#name"`.

#### Samples
| Sample | What it does |
|----|----|
| `/UpdateAKickChanList add` | Adds the name of the current channel to the list. |
| `/UpdateAKickChanList add name` or `/UpdateAKickChanList add #name` | Adds `#name` to the list. |
| `/UpdateAKickChanList list` | Displays the current list. |
| `/UpdateAKickChanList del` | Removes the current channel. |
| `/UpdateAKickChanList del name` or `/UpdateAKickChanList del #name` | Removes `#name` from the list. |

### /ListBans
Usage: `/ListBans`

This lists all bans.  If this is an AKICK channel, `/ChanServ AKICK list` is used.  Otherwise, this is a synonym for `/ban`.

### /DelBan
Usage: `/DelBan <username-or-mask>`

Removes the specified ban.  Unlike with `/KickBan`, AKICK is always used with AKICK channels and `/unban` with other channels.  Also, the value passed must be either a name or mask.  You can't combine them here.
