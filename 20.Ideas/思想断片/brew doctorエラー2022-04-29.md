---
title: "brew doctorエラー2022-04-29"
created: 2022-04-29
modified: 2022-04-29
status: 未検討
category: "思想"
tags:
  - tech
  - Homebrew
  - zsh
source: "Apple Notes"
related:
  - "[[20.Ideas/思想断片/Javaのインストール(Mac, Homebrew, 複数バージョン管理)]]"
  - "[[90.Archive/Dev report/2026-04-11]]"
---
Please note that these warnings are just used to help the Homebrew maintainers
with debugging if you file an issue. If everything you use Homebrew for is
working fine: please don't worry or file an issue; just ignore this. Thanks!

Warning: "config" scripts exist outside your system or Homebrew directories.
`./configure` scripts often look for *-config scripts to determine if
software packages are installed, and which additional flags to use when
compiling and linking.

Having additional scripts in your path can confuse software installed via
Homebrew if the config script overrides a system or Homebrew-provided
script of the same name. We found the following "config" scripts:

↓
↓
↓

vim ~/.zshrcに追記
alias brew="env PATH=${PATH/~\/opt\/anaconda3\/bin:/} brew"

#zsh