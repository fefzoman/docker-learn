.PHONY: verify docker-validate integration minikube

verify:
	python3 tools/test_site.py
	python3 labs/reader/test_local.py
	python3 labs/reader/replay.py

docker-validate:
	docker compose -f labs/reader/compose.yaml --profile checks config --quiet
	docker buildx build --check labs/reader

integration:
	bash labs/orientation.sh
	bash labs/reader/run.sh
	bash labs/reader/runtime.sh signals
	bash labs/reader/runtime.sh limits

minikube:
	bash labs/reader/minikube.sh
