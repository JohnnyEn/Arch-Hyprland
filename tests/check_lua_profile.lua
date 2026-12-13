-- Load the installed entry point with a stub for Hyprland's API.
local layout, editor, software_cursor, virtual_machine = table.unpack(arg)
local config_dir = os.getenv("HOME") .. "/.config/hypr"
package.path = config_dir .. "/?.lua;" .. package.path

local input, cursor, default_editor
local bindings, monitors, startup, commands = {}, {}, {}, {}
local unused = setmetatable({}, {
    __index = function(self) return self end,
    __call = function() end,
})

hl = setmetatable({
    config = function(values)
        input = values.input or input
        cursor = values.cursor or cursor
    end,
    env = function(key, value)
        if key == "EDITOR" then default_editor = value end
    end,
    bind = function(key, command) bindings[key] = command end,
    dsp = setmetatable({
        exec_cmd = function(command) return command end,
    }, { __index = function() return unused end }),
    monitor = function(monitor) monitors[monitor.output] = monitor.mode end,
    on = function(event, handler)
        if event == "hyprland.start" then startup[#startup + 1] = handler end
    end,
    exec_cmd = function(command) commands[#commands + 1] = command end,
}, { __index = function() return unused end })

dofile(config_dir .. "/hyprland.lua")

assert(input.kb_layout == layout, tostring(input.kb_layout))
assert(default_editor == editor, tostring(default_editor))
assert(cursor.no_hardware_cursors == (software_cursor == "true"))
assert(monitors[""] == "preferred")
assert((monitors["Virtual-1"] == "1920x1080@60") == (virtual_machine == "true"))
assert(bindings["SUPER + S"] == config_dir .. "/scripts/RofiSearch.sh")
for _, callback in ipairs(startup) do callback() end
local daemon, first_boot
for index, command in ipairs(commands) do
    if command == "awww-daemon --format xrgb" then daemon = index end
    if command == '"$HOME/.config/hypr/initial-boot.sh"' then first_boot = index end
end
assert(daemon and first_boot and daemon < first_boot)

local portals, proton, kdeconnect, network, overview = 0, false, false, false, false
for _, command in ipairs(commands) do
    if command:match("^dbus%-update%-activation%-environment %-%-systemd") then
        portals = portals + 1
        assert(command:find("WAYLAND_DISPLAY", 1, true))
        assert(command:find("XDG_CURRENT_DESKTOP", 1, true))
    end
    assert(not command:find("PortalHyprland.sh", 1, true))
    assert(not command:find("xdg-desktop-portal-hyprland", 1, true))
    assert(not command:find("kdeconnectd", 1, true))
    proton = proton or command:match("^if command %-v protonvpn%-app ")
    kdeconnect = kdeconnect or command:match("^if command %-v kdeconnect%-indicator ")
    network = network or (command:match("^if command %-v nm%-tray ") and command:find("exec nm-applet --indicator", 1, true))
    overview = overview or (command:match("^if command %-v qs ") and command:find("exec qs -c overview", 1, true))
end
assert(portals == 1 and proton and kdeconnect and network and overview)
