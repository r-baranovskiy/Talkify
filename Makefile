PYTHON ?= python3
SWIFTGEN ?= swiftgen
XCODEGEN ?= xcodegen
WORKSPACE := Talkify.xcworkspace

.PHONY: generate localization open

generate: localization
	$(XCODEGEN) generate --spec project.yml

localization:
	$(PYTHON) Scripts/sync_localizations.py
	mkdir -p Packages/TalkifyResources/Sources/TalkifyResources/Generated
	$(SWIFTGEN) config run --config swiftgen.yml

open: generate
	open $(WORKSPACE)
