APP_NAME := Things Tick

ifdef VERSION
VERSION_SET := 1
endif

install:
	pip3 install rumps py2app

dev:
	python3 main.py

build:
	rm -rf build dist
	python3 setup.py py2app
	rm -rf "/Applications/$(APP_NAME).app"
	cp -R "dist/$(APP_NAME).app" /Applications/
	@echo "✅ $(APP_NAME).app Applications klasörüne kopyalandı!"

run: build
	open "/Applications/$(APP_NAME).app"

compile:
	python3 setup.py py2app

debug: compile
	open "dist/$(APP_NAME).app/Contents/MacOS/$(APP_NAME)"

release:
ifeq ($(VERSION_SET),1)
	export VERSION=$(VERSION) && python3 setup.py py2app
	cd dist && zip -r "$(APP_NAME).app.zip" "$(APP_NAME).app"
else
	$(error VERSION not defined - use like this: make release VERSION=...)
endif
