#!/usr/bin/env pwsh
# PathManager PowerShell completion
# Install: Register-ArgumentCompleter -CommandName pathmanager -ScriptBlock { ... }

Register-ArgumentCompleter -CommandName pathmanager -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)

    $commands = @(
        'list', 'add', 'remove', 'backup', 'restore', 'diff', 'undo', 'history',
        'profile', 'contains', 'check', 'duplicates', 'sort', 'clear', 'doctor',
        'app-paths', 'known-folders', 'env', 'project'
    )

    $globalOpts = @('--version', '--help', '--color', '--json', '--no-banner', '--interactive', '-i')
    $scopes = @('user', 'system', 'both')
    $colorOpts = @('auto', 'always', 'never')

    $tokens = $commandAst.ToString().Split(' ', [StringSplitOptions]::RemoveEmptyEntries)
    $currentToken = $tokens.Count - 1

    # First token is command
    if ($tokens.Count -eq 1) {
        $commands + $globalOpts | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
            [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
        }
        return
    }

    $subCommand = $tokens[1]

    switch ($subCommand) {
        'list', 'remove', 'backup', 'restore', 'check', 'duplicates', 'sort', 'clear', 'contains' {
            $opts = @('--scope', '--json', '--yes')
            $scopes | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_)
            }
            $opts | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
        }
        'add' {
            $opts = @('--scope', '--no-validate', '--yes')
            $scopes | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_)
            }
            $opts | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
            # Complete directories
            Get-ChildItem -Directory | Where-Object { $_.FullName -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_.FullName, $_.FullName, 'ParameterValue', $_.FullName)
            }
        }
        'doctor' {
            $opts = @('--scope', '--max-length', '--fix', '--json')
            $scopes | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_)
            }
            $opts | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
        }
        'known-folders' {
            $opts = @('--scope', '--json')
            @('user', 'system', 'all') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_)
            }
            $opts | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
        }
        'profile' {
            $profileCmds = @('save', 'load', 'list', 'delete')
            $profileCmds | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
            if ($tokens.Count -gt 2) {
                $profileSub = $tokens[2]
                if ($profileSub -in @('save', 'load', 'delete')) {
                    @('user', 'system') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                        [System.Management.Automation.CompletionResult]::new($_)
                    }
                }
            }
        }
        'env' {
            $envCmds = @('list', 'get', 'set', 'delete', 'rename', 'load', 'temp')
            $envCmds | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
            if ($tokens.Count -gt 2) {
                $envSub = $tokens[2]
                switch ($envSub) {
                    'list', 'get', 'delete' {
                        @('user', 'system') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_)
                        }
                    }
                    'set' {
                        @('user', 'system') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_)
                        }
                        @('string', 'expand') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
                        }
                    }
                    'load' {
                        @('user', 'system') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_)
                        }
                        Get-ChildItem -File -Filter '*.env' | Where-Object { $_.Name -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_.Name, $_.Name, 'ParameterValue', $_.Name)
                        }
                    }
                }
            }
        }
        'project' {
            $projectCmds = @('init', 'trust', 'untrust', 'list-trusted', 'apply', 'snapshot', 'diff', 'hook')
            $projectCmds | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
            if ($tokens.Count -gt 2) {
                $projectSub = $tokens[2]
                switch ($projectSub) {
                    'apply' {
                        @('--auto-trust', '--scope') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
                        }
                        @('user', 'system', 'both') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_)
                        }
                    }
                    'trust', 'untrust' {
                        Get-ChildItem -Directory | Where-Object { $_.FullName -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_.FullName, $_.FullName, 'ParameterValue', $_.FullName)
                        }
                    }
                }
            }
        }
        'app-paths' {
            $appPathsCmds = @('list', 'add', 'delete')
            $appPathsCmds | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
            if ($tokens.Count -gt 2) {
                $appPathsSub = $tokens[2]
                switch ($appPathsSub) {
                    'list', 'delete' {
                        @('user', 'system') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_)
                        }
                    }
                    'add' {
                        @('user', 'system') | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_)
                        }
                        Get-ChildItem -File -Filter '*.exe' | Where-Object { $_.Name -like "$wordToComplete*" } | ForEach-Object {
                            [System.Management.Automation.CompletionResult]::new($_.FullName, $_.FullName, 'ParameterValue', $_.FullName)
                        }
                    }
                }
            }
        }
        default {
            $globalOpts | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
            $colorOpts | Where-Object { $_ -like "$wordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
            }
        }
    }
}