#!/usr/bin/env fish
# PathManager Fish completion
# Install: copy to ~/.config/fish/completions/

function __fish_pathmanager_needs_command
    set -l cmd (commandline -opc)
    if [ (count $cmd) -eq 1 -o (count $cmd) -eq 2 ]
        return 0
    end
    return 1
end

complete -c pathmanager -n '__fish_pathmanager_needs_command' -f \
    -a "list add remove backup restore diff undo history profile contains check duplicates sort clear doctor app-paths known-folders env project" \
    -l "version help color json no-banner interactive" \
    -o "-i"

# Global options
complete -c pathmanager -l "version" -d "Show version"
complete -c pathmanager -l "help" -d "Show help"
complete -c pathmanager -l "color" -d "Color output mode" -a "auto always never"
complete -c pathmanager -l "json" -d "JSON output"
complete -c pathmanager -l "no-banner" -d "Hide banner"
complete -c pathmanager -l "interactive" -o "-i" -d "Interactive mode"

# Scope option
complete -c pathmanager -l "scope" -d "Scope" -a "user system both"

# Subcommand completions
complete -c pathmanager -n "__fish_seen_subcommand_from list remove backup restore check duplicates sort clear contains" \
    -l "scope" -a "user system both" -d "Scope"
complete -c pathmanager -n "__fish_seen_subcommand_from list remove backup restore check duplicates sort clear contains" \
    -l "json" -d "JSON output"
complete -c pathmanager -n "__fish_seen_subcommand_from list remove backup restore check duplicates sort clear contains" \
    -l "yes" -d "Auto-confirm"

complete -c pathmanager -n "__fish_seen_subcommand_from add" \
    -l "scope" -a "user system both" -d "Scope"
complete -c pathmanager -n "__fish_seen_subcommand_from add" \
    -l "no-validate" -d "Skip directory validation"
complete -c pathmanager -n "__fish_seen_subcommand_from add" \
    -l "yes" -d "Auto-confirm"

complete -c pathmanager -n "__fish_seen_subcommand_from doctor" \
    -l "scope" -a "user system both" -d "Scope"
complete -c pathmanager -n "__fish_seen_subcommand_from doctor" \
    -l "max-length" -d "Maximum PATH length warning threshold"
complete -c pathmanager -n "__fish_seen_subcommand_from doctor" \
    -l "fix" -d "Auto-fix issues"
complete -c pathmanager -n "__fish_seen_subcommand_from doctor" \
    -l "json" -d "JSON output"

complete -c pathmanager -n "__fish_seen_subcommand_from known-folders" \
    -l "scope" -a "user system all" -d "Scope"
complete -c pathmanager -n "__fish_seen_subcommand_from known-folders" \
    -l "json" -d "JSON output"

# Profile subcommands
complete -c pathmanager -n "__fish_seen_subcommand_from profile" \
    -a "save load list delete" \
    -d "Profile commands"

complete -c pathmanager -n "__fish_seen_subcommand_from profile; __fish_seen_subcommand_from save load delete" \
    -l "scope" -a "user system" -d "Scope"

# Env subcommands
complete -c pathmanager -n "__fish_seen_subcommand_from env" \
    -a "list get set delete rename load temp" \
    -d "Env commands"

complete -c pathmanager -n "__fish_seen_subcommand_from env; __fish_seen_subcommand_from list get delete" \
    -l "scope" -a "user system" -d "Scope"

complete -c pathmanager -n "__fish_seen_subcommand_from env; __fish_seen_subcommand_from set" \
    -l "scope" -a "user system" -d "Scope"
complete -c pathmanager -n "__fish_seen_subcommand_from env; __fish_seen_subcommand_from set" \
    -l "type" -a "string expand" -d "Variable type"

complete -c pathmanager -n "__fish_seen_subcommand_from env; __fish_seen_subcommand_from load" \
    -l "scope" -a "user system" -d "Scope"
complete -c pathmanager -n "__fish_seen_subcommand_from env; __fish_seen_subcommand_from load" \
    -l "override" -d "Override existing variables"
complete -c pathmanager -n "__fish_seen_subcommand_from env; __fish_seen_subcommand_from load" \
    -F

# Project subcommands
complete -c pathmanager -n "__fish_seen_subcommand_from project" \
    -a "init trust untrust list-trusted apply snapshot diff hook" \
    -d "Project commands"

complete -c pathmanager -n "__fish_seen_subcommand_from project; __fish_seen_subcommand_from apply" \
    -l "auto-trust" -d "Auto-trust project"
complete -c pathmanager -n "__fish_seen_subcommand_from project; __fish_seen_subcommand_from apply" \
    -l "scope" -a "user system both" -d "Scope"

complete -c pathmanager -n "__fish_seen_subcommand_from project; __fish_seen_subcommand_from trust untrust" \
    -F

# App-paths subcommands
complete -c pathmanager -n "__fish_seen_subcommand_from app-paths" \
    -a "list add delete" \
    -d "App-paths commands"

complete -c pathmanager -n "__fish_seen_subcommand_from app-paths; __fish_seen_subcommand_from list delete" \
    -l "scope" -a "user system" -d "Scope"

complete -c pathmanager -n "__fish_seen_subcommand_from app-paths; __fish_seen_subcommand_from add" \
    -l "scope" -a "user system" -d "Scope"
complete -c pathmanager -n "__fish_seen_subcommand_from app-paths; __fish_seen_subcommand_from add" \
    -F