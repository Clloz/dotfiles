#!/bin/zsh

# Status
alias gst='git status'
alias gss='git status --short'

# Add
alias ga='git add'
alias gaa='git add --all'

# Restore
alias gr='git restore'
alias grs='git restore --staged'

# Branch
alias gb='git branch'
alias gba='git branch --all'
alias gbv='git branch -vv'
alias gbd='git branch -d'
alias gbD='git branch -D'

# Switch
alias gsw='git switch'
alias gsc='git switch -c'
alias gswp='git switch -'

# Commit
alias gc='git commit'
alias gcm='git commit -m'
alias gca='git commit --amend'

# Diff
alias gd='git diff'
alias gds='git diff --staged'

# Log
alias glo='git log --oneline --decorate --graph'
alias glog="git log --graph --pretty=format:'%C(auto)%h%d %s %C(black)%C(bold)%cr' --abbrev-commit"

# Remote
alias gf='git fetch'
alias gfa='git fetch --all --prune'
alias gl='git pull'
alias gp='git push'
alias gpu='git push -u origin HEAD'
alias gpf='git push --force-with-lease'

# Merge
alias gm='git merge'

# Rebase
alias grb='git rebase'
alias grbi='git rebase -i'
alias grbc='git rebase --continue'
alias grba='git rebase --abort'

# Cherry-pick
alias gcp='git cherry-pick'

# Stash
alias gsta='git stash push'
alias gstl='git stash list'
alias gstp='git stash pop'

# Worktree
alias gwt='git worktree'
alias gwtl='git worktree list'

# Tag
alias gt='git tag'

# Blame
alias gbl='git blame'

# 追踪代码行的演变历史
function glh() {
    case $# in
        2)
            git log -L "$1,$1:$2"
            ;;
        3)
            git log -L "$1,$2:$3"
            ;;
        *)
            echo "Usage: glh <line> <file>"
            echo "       glh <start> <end> <file>"
            return 1
            ;;
    esac
}

# 自动补全 gerrit-push branch
function gerrit-push() {
    if (( $# != 1 )); then
        echo "Usage: gerrit-push <target-branch>"
        return 1
    fi

    git push origin "HEAD:refs/for/$1"
}

alias gpref='gerrit-push'

function _gerrit_push() {
    local -a branches

    branches=("${(@f)$(git for-each-ref \
        --format='%(refname:strip=3)' \
        refs/remotes/origin/)}")

    branches=("${(@)branches:#HEAD}")

    _describe 'target branch' branches
}

compdef _gerrit_push gerrit-push gpref

