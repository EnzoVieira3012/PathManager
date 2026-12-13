#!/usr/bin/env bash
# PathManager Bash completion
# Install: source this file in ~/.bashrc or copy to /etc/bash_completion.d/

_pathmanager_completions() {
    local cur prev opts base
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    opts="list add remove backup restore diff undo history profile contains check duplicates sort clear doctor app-paths known-folders env project --version --help --color --json --no-banner --interactive -i"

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
    esac

    # Main commands
    if [[ ${COMP_CWORD} -eq 1 ]]; then
        COMPREPLY=( $(compgen -W "${opts}" -- "${cur}") )
        return 0
    fi

    return 0
}

complete -F _pathmanager_completions pathmanager