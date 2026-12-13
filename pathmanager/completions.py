"""Dynamic shell completion generation for PathManager."""

BASH_COMPLETION = '''#!/usr/bin/env bash
# PathManager Bash completion
# Install: source this file in ~/.bashrc or copy to /etc/bash_completion.d/

_pathmanager_completions() {
    local cur prev opts base
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    opts="list add remove backup restore diff undo history profile contains check duplicates sort clear doctor app-paths known-folders env project completions --version --help --color --json --no-banner --interactive -i"

    # Global flags
    case "${prev}" in
        --color)
            COMPREPLY=( $(compgen -W "auto always never" -- "${cur}") )
            return 0
            ;;
        --scope)
            COMPREPLY=( $(compgen -W "user system both" -- "${cur}") )
            return 0
            ;;
    esac

    # Subcommand-specific completions
    case "${prev}" in
        list|add|remove|doctor|backup|restore)
            if [[ "${COMP_WORDS[COMP_CWORD-2]}" == "pathmanager" ]]; then
                COMPREPLY=( $(compgen -W "--scope --json --yes" -- "${cur}") )
                return 0
            fi
            ;;
        add)
            if [[ "${COMP_WORDS[COMP_CWORD-2]}" == "pathmanager" ]]; then
                COMPREPLY=( $(compgen -W "--scope --no-validate --yes" -- "${cur}") )
                return 0
            fi
            ;;
        env)
            COMPREPLY=( $(compgen -W "list get set delete rename load temp" -- "${cur}") )
            return 0
            ;;
        project)
            COMPREPLY=( $(compgen -W "init trust untrust list-trusted apply snapshot diff hook" -- "${cur}") )
            return 0
            ;;
        app-paths)
            COMPREPLY=( $(compgen -W "list add delete" -- "${cur}") )
            return 0
            ;;
        known-folders)
            COMPREPLY=( $(compgen -W "--scope --json" -- "${cur}") )
            return 0
            ;;
        doctor)
            COMPREPLY=( $(compgen -W "--scope --max-length --fix --json" -- "${cur}") )
            return 0
            ;;
        profile)
            COMPREPLY=( $(compgen -W "save load list delete" -- "${cur}") )
            return 0
            ;;
        completions)
            COMPREPLY=( $(compgen -W "bash zsh powershell fish" -- "${cur}") )
            return 0
            ;;
    esac

    # Main commands
    if [[ ${COMP_CWORD} -eq 1 ]]; then
        COMPREPLY=( $(compgen -W "${opts}" -- "${cur}") )
        return 0
    fi

    return 0
}

complete -F _pathmanager_completions pathmanager
'''

ZSH_COMPLETION = '''#compdef pathmanager

# PathManager Zsh completion
# Install: place in $fpath (e.g., ~/.zsh/completions/_pathmanager) and run compinit

_arguments -C \
    '(-h --help)'{-h,--help}'[Show help]' \
    '(-v --version)'{-v,--version}'[Show version]' \
    '--color=[Color mode]: :(auto always never)' \
    '--json[Output JSON]' \
    '--no-banner[Suppress banner]' \
    '(-i --interactive)'{-i,--interactive}'[Interactive mode]' \
    ':command:->command' \
    '*::arg:->args'

case $state in
    command)
        _values 'command' \
            'list[List PATH entries]' \
            'add[Add directory to PATH]' \
            'remove[Remove directory from PATH]' \
            'backup[Backup PATH to JSON]' \
            'restore[Restore PATH from backup]' \
            'diff[Compare two backups]' \
            'undo[Restore last PATH state]' \
            'history[Show modification history]' \
            'profile[Manage profiles]' \
            'contains[Check if path exists in PATH]' \
            'check[Validate PATH entries]' \
            'duplicates[Find duplicates]' \
            'sort[Sort PATH entries]' \
            'clear[Remove invalid entries]' \
            'doctor[Run health checks]' \
            'app-paths[Manage App Paths]' \
            'known-folders[List Known Folders]' \
            'env[Manage environment variables]' \
            'project[Manage project configs]' \
            'completions[Generate completion scripts]'
        ;;
    args)
        case $words[1] in
            list|add|remove|backup|restore|doctor)
                _arguments \
                    '--scope=[Scope]: :(user system both)' \
                    '--json[Output JSON]' \
                    '--yes[Skip confirmation]'
                ;;
            add)
                _arguments \
                    '--scope=[Scope]: :(user system both)' \
                    '--no-validate[Skip validation]' \
                    '--yes[Skip confirmation]' \
                    ':path:_files'
                ;;
            env)
                _arguments \
                    ':subcommand:(list get set delete rename load temp)' \
                    '*:: :_pathmanager_env'
                ;;
            project)
                _arguments \
                    ':subcommand:(init trust untrust list-trusted apply snapshot diff hook)' \
                    '*:: :_pathmanager_project'
                ;;
            app-paths)
                _arguments \
                    ':subcommand:(list add delete)' \
                    '*:: :_pathmanager_app_paths'
                ;;
            known-folders)
                _arguments \
                    '--scope=[Scope]: :(user system all)' \
                    '--json[Output JSON]'
                ;;
            doctor)
                _arguments \
                    '--scope=[Scope]: :(user system both)' \
                    '--max-length=[Max length]' \
                    '--fix[Auto-fix issues]' \
                    '--json[Output JSON]'
                ;;
            profile)
                _arguments \
                    ':subcommand:(save load list delete)' \
                    '*:: :_pathmanager_profile'
                ;;
            completions)
                _values 'shell' 'bash' 'zsh' 'powershell' 'fish'
                ;;
        esac
        ;;
esac

_pathmanager_env() {
    case $words[2] in
        list)
            _arguments '--scope=[Scope]: :(user system both)' '--json[Output JSON]'
            ;;
        get)
            _arguments '--scope=[Scope]: :(user system both)' ':name:' '--json[Output JSON]'
            ;;
        set)
            _arguments '--scope=[Scope]: :(user system both)' ':name:' ':value:' '--json[Output JSON]' '--yes[Skip confirmation]'
            ;;
        delete)
            _arguments '--scope=[Scope]: :(user system both)' ':name:' '--force[Skip confirmation]' '--json[Output JSON]'
            ;;
        rename)
            _arguments '--scope=[Scope]: :(user system both)' ':old:' ':new:' '--json[Output JSON]' '--yes[Skip confirmation]'
            ;;
        load)
            _arguments '--scope=[Scope]: :(user system both)' '--override[Override existing]' ':file:_files'
            ;;
        temp)
            _arguments ':name:' ':value:'
            ;;
    esac
}

_pathmanager_project() {
    case $words[2] in
        init)
            _arguments '--force[Overwrite existing]' ':path:_files'
            ;;
        trust|untrust)
            _arguments ':path:_files'
            ;;
        list-trusted)
            _arguments '--json[Output JSON]'
            ;;
        apply)
            _arguments '--scope=[Scope]: :(user system both)' '--auto-trust[Auto-trust project]' '--json[Output JSON]' ':config:_files'
            ;;
        snapshot)
            _arguments '--scope=[Scope]: :(user system both)' ':file:_files'
            ;;
        diff)
            _arguments ':file1:_files' ':file2:_files'
            ;;
        hook)
            _arguments ':subcommand:(install generate)'
            ;;
    esac
}

_pathmanager_app_paths() {
    case $words[2] in
        list)
            _arguments '--scope=[Scope]: :(user system both)' '--json[Output JSON]'
            ;;
        add)
            _arguments '--scope=[Scope]: :(user system both)' ':name:' ':path:_files'
            ;;
        delete)
            _arguments '--scope=[Scope]: :(user system both)' ':name:'
            ;;
    esac
}

_pathmanager_profile() {
    case $words[2] in
        save)
            _arguments '--scope=[Scope]: :(user system both)' ':name:'
            ;;
        load)
            _arguments '--scope=[Scope]: :(user system both)' ':name:' '--json[Output JSON]'
            ;;
        list)
            _arguments '--json[Output JSON]'
            ;;
        delete)
            _arguments ':name:' '--json[Output JSON]'
            ;;
    esac
}
'''

POWERSHELL_COMPLETION = '''<#
.SYNOPSIS
    PathManager PowerShell tab completion
.DESCRIPTION
    Register with: Register-ArgumentCompleter -CommandName pathmanager -ScriptBlock { ... }
    Or dot-source this file in your PowerShell profile.
#>

Register-ArgumentCompleter -CommandName pathmanager -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)

    $commands = @(
        'list', 'add', 'remove', 'backup', 'restore', 'diff', 'undo', 'history',
        'profile', 'contains', 'check', 'duplicates', 'sort', 'clear', 'doctor',
        'app-paths', 'known-folders', 'env', 'project', 'completions'
    )

    $globalFlags = @('--version', '--help', '--color', '--json', '--no-banner', '--interactive', '-i')
    $scopes = @('user', 'system', 'both')

    $tokens = $commandAst.CommandElements
    $tokenCount = $tokens.Count

    if ($tokenCount -le 2) {
        # First argument - suggest commands and global flags
        ($commands + $globalFlags) | Where-Object { $_ -like "$wordToComplete*" }
        return
    }

    $firstArg = $tokens[1].Value
    $prevArg = if ($tokenCount -ge 3) { $tokens[$tokenCount - 2].Value } else { '' }

    switch ($firstArg) {
        'list' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--json', '--yes') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'add' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            if ($prevArg -in @('--no-validate', '--yes')) { return }
            ('--scope', '--no-validate', '--yes') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'remove' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--json', '--yes') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'backup' {
            if ($prevArg -in @('-o', '--output')) { return }
            ('-o', '--output', '--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'restore' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'diff' { }
        'undo' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'history' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            if ($prevArg -in @('--limit', '-n')) { return }
            ('--scope', '--limit', '-n', '--json') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'profile' {
            $sub = @('save', 'load', 'list', 'delete')
            if ($tokenCount -eq 3) { $sub | Where-Object { $_ -like "$wordToComplete*" }; return }
            $subCmd = $tokens[2].Value
            switch ($subCmd) {
                'save' {
                    if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
                    ('--scope') | Where-Object { $_ -like "$wordToComplete*" }
                }
                'load' {
                    if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
                    ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" }
                }
                'list' { ('--json') | Where-Object { $_ -like "$wordToComplete*" } }
                'delete' { ('--json') | Where-Object { $_ -like "$wordToComplete*" } }
            }
        }
        'contains' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'check' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'duplicates' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'sort' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--json', '--yes') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'clear' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--dry-run', '--force', '--json', '--yes') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'doctor' {
            if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
            if ($prevArg -in @('--max-length')) { return }
            ('--scope', '--max-length', '--fix', '--json') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'app-paths' {
            $sub = @('list', 'add', 'delete')
            if ($tokenCount -eq 3) { $sub | Where-Object { $_ -like "$wordToComplete*" }; return }
            $subCmd = $tokens[2].Value
            switch ($subCmd) {
                'list' {
                    if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
                    ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" }
                }
                'add' {
                    if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
                    ('--scope') | Where-Object { $_ -like "$wordToComplete*" }
                }
                'delete' {
                    if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }
                    ('--scope') | Where-Object { $_ -like "$wordToComplete*" }
                }
            }
        }
        'known-folders' {
            if ($prevArg -in @('--scope')) { @('user', 'system', 'all') | Where-Object { $_ -like "$wordToComplete*" }; return }
            ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" }
        }
        'env' {
            $sub = @('list', 'get', 'set', 'delete', 'rename', 'load', 'temp')
            if ($tokenCount -eq 3) { $sub | Where-Object { $_ -like "$wordToComplete*" }; return }
            $subCmd = $tokens[2].Value
            switch ($subCmd) {
                'list' { if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }; ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" } }
                'get' { if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }; ('--scope', '--json') | Where-Object { $_ -like "$wordToComplete*" } }
                'set' { if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }; ('--scope', '--json', '--yes') | Where-Object { $_ -like "$wordToComplete*" } }
                'delete' { if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }; ('--scope', '--force', '--json') | Where-Object { $_ -like "$wordToComplete*" } }
                'rename' { if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }; ('--scope', '--json', '--yes') | Where-Object { $_ -like "$wordToComplete*" } }
                'load' { if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }; ('--scope', '--override') | Where-Object { $_ -like "$wordToComplete*" } }
                'temp' { }
            }
        }
        'project' {
            $sub = @('init', 'trust', 'untrust', 'list-trusted', 'apply', 'snapshot', 'diff', 'hook')
            if ($tokenCount -eq 3) { $sub | Where-Object { $_ -like "$wordToComplete*" }; return }
            $subCmd = $tokens[2].Value
            switch ($subCmd) {
                'init' { if ($prevArg -in @('--force')) { return }; ('--force') | Where-Object { $_ -like "$wordToComplete*" } }
                'trust' { }
                'untrust' { }
                'list-trusted' { ('--json') | Where-Object { $_ -like "$wordToComplete*" } }
                'apply' { if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }; ('--scope', '--auto-trust', '--json') | Where-Object { $_ -like "$wordToComplete*" } }
                'snapshot' { if ($prevArg -in @('--scope')) { $scopes | Where-Object { $_ -like "$wordToComplete*" }; return }; ('--scope') | Where-Object { $_ -like "$wordToComplete*" } }
                'diff' { }
                'hook' { @('install', 'generate') | Where-Object { $_ -like "$wordToComplete*" } }
            }
        }
        'completions' {
            @('bash', 'zsh', 'powershell', 'fish') | Where-Object { $_ -like "$wordToComplete*" }
        }
        default {
            ($commands + $globalFlags) | Where-Object { $_ -like "$wordToComplete*" }
        }
    }
}
'''

FISH_COMPLETION = '''# PathManager Fish completion
# Install: copy to ~/.config/fish/completions/pathmanager.fish

complete -c pathmanager -f

# Global flags
complete -c pathmanager -l version -d "Show version" -s v
complete -c pathmanager -l help -d "Show help" -s h
complete -c pathmanager -l color -d "Color mode" -a "auto always never"
complete -c pathmanager -l json -d "Output JSON"
complete -c pathmanager -l no-banner -d "Suppress banner"
complete -c pathmanager -l interactive -d "Interactive mode" -s i
complete -c pathmanager -l scope -d "Scope" -a "user system both"

# Main commands
complete -c pathmanager -n "__fish_use_subcommand" -a "list" -d "List PATH entries"
complete -c pathmanager -n "__fish_use_subcommand" -a "add" -d "Add directory to PATH"
complete -c pathmanager -n "__fish_use_subcommand" -a "remove" -d "Remove directory from PATH"
complete -c pathmanager -n "__fish_use_subcommand" -a "backup" -d "Backup PATH to JSON"
complete -c pathmanager -n "__fish_use_subcommand" -a "restore" -d "Restore PATH from backup"
complete -c pathmanager -n "__fish_use_subcommand" -a "diff" -d "Compare two backups"
complete -c pathmanager -n "__fish_use_subcommand" -a "undo" -d "Restore last PATH state"
complete -c pathmanager -n "__fish_use_subcommand" -a "history" -d "Show modification history"
complete -c pathmanager -n "__fish_use_subcommand" -a "profile" -d "Manage profiles"
complete -c pathmanager -n "__fish_use_subcommand" -a "contains" -d "Check if path exists in PATH"
complete -c pathmanager -n "__fish_use_subcommand" -a "check" -d "Validate PATH entries"
complete -c pathmanager -n "__fish_use_subcommand" -a "duplicates" -d "Find duplicates"
complete -c pathmanager -n "__fish_use_subcommand" -a "sort" -d "Sort PATH entries"
complete -c pathmanager -n "__fish_use_subcommand" -a "clear" -d "Remove invalid entries"
complete -c pathmanager -n "__fish_use_subcommand" -a "doctor" -d "Run health checks"
complete -c pathmanager -n "__fish_use_subcommand" -a "app-paths" -d "Manage App Paths"
complete -c pathmanager -n "__fish_use_subcommand" -a "known-folders" -d "List Known Folders"
complete -c pathmanager -n "__fish_use_subcommand" -a "env" -d "Manage environment variables"
complete -c pathmanager -n "__fish_use_subcommand" -a "project" -d "Manage project configs"
complete -c pathmanager -n "__fish_use_subcommand" -a "completions" -d "Generate completion scripts"

# Subcommand options
complete -c pathmanager -n "__fish_seen_subcommand_from list add remove backup restore doctor sort clear contains check duplicates" -l scope -a "user system both"
complete -c pathmanager -n "__fish_seen_subcommand_from list add remove backup restore doctor sort clear contains check duplicates undo history" -l json
complete -c pathmanager -n "__fish_seen_subcommand_from add" -l no-validate
complete -c pathmanager -n "__fish_seen_subcommand_from add remove backup restore sort clear doctor" -l yes
complete -c pathmanager -n "__fish_seen_subcommand_from backup" -s o -l output -d "Output file"
complete -c pathmanager -n "__fish_seen_subcommand_from history" -l limit -d "Limit entries" -s n
complete -c pathmanager -n "__fish_seen_subcommand_from doctor" -l max-length -d "Max PATH length" -l fix -d "Auto-fix issues"
complete -c pathmanager -n "__fish_seen_subcommand_from known-folders" -l scope -a "user system all"

# env subcommands
complete -c pathmanager -n "__fish_seen_subcommand_from env" -a "list get set delete rename load temp"
complete -c pathmanager -n "__fish_seen_subcommand_from env/list env/get env/set env/delete env/rename" -l scope -a "user system both"
complete -c pathmanager -n "__fish_seen_subcommand_from env/list env/get env/set env/delete env/rename" -l json
complete -c pathmanager -n "__fish_seen_subcommand_from env/delete" -l force
complete -c pathmanager -n "__fish_seen_subcommand_from env/set env/rename" -l yes
complete -c pathmanager -n "__fish_seen_subcommand_from env/load" -l override

# project subcommands
complete -c pathmanager -n "__fish_seen_subcommand_from project" -a "init trust untrust list-trusted apply snapshot diff hook"
complete -c pathmanager -n "__fish_seen_subcommand_from project/init" -l force
complete -c pathmanager -n "__fish_seen_subcommand_from project/apply" -l scope -a "user system both" -l auto-trust -l json
complete -c pathmanager -n "__fish_seen_subcommand_from project/snapshot" -l scope -a "user system both"
complete -c pathmanager -n "__fish_seen_subcommand_from project/hook" -a "install generate"
complete -c pathmanager -n "__fish_seen_subcommand_from project/list-trusted" -l json

# app-paths subcommands
complete -c pathmanager -n "__fish_seen_subcommand_from app-paths" -a "list add delete"
complete -c pathmanager -n "__fish_seen_subcommand_from app-paths/list app-paths/add app-paths/delete" -l scope -a "user system both"
complete -c pathmanager -n "__fish_seen_subcommand_from app-paths/list" -l json

# profile subcommands
complete -c pathmanager -n "__fish_seen_subcommand_from profile" -a "save load list delete"
complete -c pathmanager -n "__fish_seen_subcommand_from profile/save profile/load" -l scope -a "user system both"
complete -c pathmanager -n "__fish_seen_subcommand_from profile/load profile/list profile/delete" -l json

# completions subcommand
complete -c pathmanager -n "__fish_seen_subcommand_from completions" -a "bash zsh powershell fish"
'''


def generate_completion(shell: str) -> str:
    """Generate completion script for the specified shell."""
    shell = shell.lower()
    if shell == "bash":
        return BASH_COMPLETION
    elif shell == "zsh":
        return ZSH_COMPLETION
    elif shell == "powershell":
        return POWERSHELL_COMPLETION
    elif shell == "fish":
        return FISH_COMPLETION
    else:
        raise ValueError(f"Unsupported shell: {shell}. Supported: bash, zsh, powershell, fish")
