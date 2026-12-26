APP_ID     := io.github.akkirrai1337.Hibiki
BRANCH     := stable
MANIFEST   := $(APP_ID).yml
BUILD_DIR  := build-dir
REPO_DIR   := repo
BUILDER    ?= flatpak run org.flatpak.Builder

.PHONY: all build install run bundle clean lint

all: install

build:
	$(BUILDER) --force-clean --user --default-branch=$(BRANCH) --repo=$(REPO_DIR) $(BUILD_DIR) $(MANIFEST)

install: build
	flatpak install --user -y --reinstall ./$(REPO_DIR) $(APP_ID)//$(BRANCH)

run:
	flatpak run $(APP_ID)//$(BRANCH)

bundle: build
	flatpak build-bundle $(REPO_DIR) $(APP_ID).flatpak $(APP_ID) $(BRANCH)

clean:
	rm -rf $(BUILD_DIR) $(REPO_DIR) .flatpak-builder $(APP_ID).flatpak

lint:
	flatpak run --command=flatpak-builder-lint org.flatpak.Builder manifest $(MANIFEST)
	flatpak run --command=flatpak-builder-lint org.flatpak.Builder appstream $(APP_ID).metainfo.xml
