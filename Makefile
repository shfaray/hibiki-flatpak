APP_ID     := io.github.akkirrai1337.Hibiki
BRANCH     := stable
MANIFEST   := $(APP_ID).yml
BUILD_DIR  := build-dir
REPO_DIR   := repo
PAGES_DIR  := public
BUILDER    ?= flatpak run org.flatpak.Builder

.PHONY: all build update-repo pages install run bundle bundle-repo clean lint

all: install

build:
	$(BUILDER) --force-clean --user --default-branch=$(BRANCH) --repo=$(REPO_DIR) $(BUILD_DIR) $(MANIFEST)

update-repo: build
	flatpak build-update-repo --generate-static-deltas --prune --prune-depth=1 $(REPO_DIR)

pages: update-repo
	rm -rf $(PAGES_DIR)
	mkdir -p $(PAGES_DIR)
	cp -a $(REPO_DIR) $(PAGES_DIR)/repo
	cp hibiki.flatpakrepo $(PAGES_DIR)/hibiki.flatpakrepo
	cp static/index.html $(PAGES_DIR)/index.html
	rm -f $(PAGES_DIR)/repo/.lock

install: build
	flatpak install --user -y --reinstall ./$(REPO_DIR) $(APP_ID)//$(BRANCH)

run:
	flatpak run $(APP_ID)//$(BRANCH)

bundle: build
	flatpak build-bundle $(REPO_DIR) $(APP_ID).flatpak $(APP_ID) $(BRANCH)

bundle-repo:
	flatpak build-bundle $(REPO_DIR) $(APP_ID).flatpak $(APP_ID) $(BRANCH)

clean:
	rm -rf $(BUILD_DIR) $(REPO_DIR) $(PAGES_DIR) .flatpak-builder $(APP_ID).flatpak

lint:
	flatpak run --command=flatpak-builder-lint org.flatpak.Builder manifest $(MANIFEST)
	flatpak run --command=flatpak-builder-lint org.flatpak.Builder appstream $(APP_ID).metainfo.xml
