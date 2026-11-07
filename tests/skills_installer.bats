#!/usr/bin/env bats

load 'helpers/common'

setup() {
  common_setup
  DUMMY_DIR="$HOME/.config/dummy/skills"
  UNIVERSAL_DIR="$HOME/.agents/skills"
  WILDCARD_REPO="example/wildcard-uninstall-fixture"
  WILDCARD_SKILL="wildcard-uninstall-fixture"

  if [[ -e "$UNIVERSAL_DIR/open-knowledge" || -L "$UNIVERSAL_DIR/open-knowledge" ]]; then
    fail "fixture path already exists: $UNIVERSAL_DIR/open-knowledge"
  fi
  if [[ -e "$UNIVERSAL_DIR/$WILDCARD_SKILL" || -L "$UNIVERSAL_DIR/$WILDCARD_SKILL" ]]; then
    fail "fixture path already exists: $UNIVERSAL_DIR/$WILDCARD_SKILL"
  fi

  rm -rf "$DUMMY_DIR"
  ln -s "open-knowledge-discovery" "$UNIVERSAL_DIR/open-knowledge"
}

teardown() {
  rm -f "$UNIVERSAL_DIR/open-knowledge"
  rm -rf "$UNIVERSAL_DIR/$WILDCARD_SKILL"
  common_teardown
}

link_fixture_skills() {
  run task -s link-one-skill-to-one-agent SKILL=open-knowledge-discovery AGENT=dummy SKILL_DIRS_FILE=tests/configs/skill-dirs.yaml
  assert_exit 0 "$status"
  run task -s link-one-skill-to-one-agent SKILL=open-knowledge AGENT=dummy SKILL_DIRS_FILE=tests/configs/skill-dirs.yaml
  assert_exit 0 "$status"
}

install_fake_gh() {
  cat >"$TEST_STUBS_DIR/gh" <<'EOF'
#!/usr/bin/env bash
if [[ "$1" == "skill" && "$2" == "install" ]]; then
  mkdir -p "$HOME/.agents/skills/wildcard-uninstall-fixture"
  exit 0
fi
if [[ "$1" == "skill" && "$2" == "list" ]]; then
  for argument in "$@"; do
    if [[ "$argument" == "--jq" ]]; then
      printf '%s\n' 'example/wildcard-uninstall-fixture/wildcard-uninstall-fixture'
      exit 0
    fi
  done
  printf '%s\n' '[{"skillName":"wildcard-uninstall-fixture","sourceURL":"https://github.com/example/wildcard-uninstall-fixture"}]'
  exit 0
fi
echo "Unexpected gh invocation: $*" >&2
exit 1
EOF
  chmod +x "$TEST_STUBS_DIR/gh"
}

@test "uninstall preserves object entries whose desired state is installed" {
  link_fixture_skills

  run task -s uninstall SKILL_DIRS_FILE=tests/configs/skill-dirs.yaml SKILLS_METADATA_FILE=tests/configs/skills-install-test.yaml AGENTS=dummy

  assert_exit 0 "$status"
  [[ -e "$DUMMY_DIR/open-knowledge-discovery" ]]
  [[ -e "$DUMMY_DIR/open-knowledge" ]]
}

@test "uninstall removes only a skill whose object entry has installed false" {
  link_fixture_skills

  run task -s uninstall SKILL_DIRS_FILE=tests/configs/skill-dirs.yaml SKILLS_METADATA_FILE=tests/configs/skills-uninstall-test.yaml AGENTS=dummy

  assert_exit 0 "$status"
  [[ -e "$DUMMY_DIR/open-knowledge-discovery" ]]
  [[ ! -e "$DUMMY_DIR/open-knowledge" ]]
  [[ ! -L "$DUMMY_DIR/open-knowledge" ]]
}

@test "uninstall resolves a false wildcard entry from its exact source URL" {
  install_fake_gh

  run task -s install-skills-from-repo REPO="$WILDCARD_REPO" SKILLS='*' INSTALLED=true AGENTS=dummy SKILL_DIRS_FILE=tests/configs/skill-dirs.yaml
  assert_exit 0 "$status"
  [[ -e "$DUMMY_DIR/$WILDCARD_SKILL" ]]

  run task -s uninstall-skills-from-repo REPO="$WILDCARD_REPO" SKILLS='*' INSTALLED=false AGENTS=dummy SKILL_DIRS_FILE=tests/configs/skill-dirs.yaml

  assert_exit 0 "$status"
  [[ ! -e "$DUMMY_DIR/$WILDCARD_SKILL" ]]
  [[ ! -L "$DUMMY_DIR/$WILDCARD_SKILL" ]]
}

@test "dry-run install exits successfully" {
  run task --dry install

  assert_exit 0 "$status"
}
