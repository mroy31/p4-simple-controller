
proto: 
	python3 -m grpc_tools.protoc --proto_path=. \
	    --pyi_out=. --python_out=. --grpc_python_out=. \
		google/rpc/code.proto
	python3 -m grpc_tools.protoc --proto_path=. \
	    --pyi_out=. --python_out=. --grpc_python_out=. \
		google/rpc/status.proto
	python3 -m grpc_tools.protoc --proto_path=. \
	    --pyi_out=. --python_out=. --grpc_python_out=. \
		p4/config/v1/p4types.proto
	python3 -m grpc_tools.protoc --proto_path=. \
	    --pyi_out=. --python_out=. --grpc_python_out=. \
		p4/config/v1/p4info.proto
	python3 -m grpc_tools.protoc --proto_path=. \
	    --pyi_out=. --python_out=. --grpc_python_out=. \
		p4/tmp/p4config.proto
	python3 -m grpc_tools.protoc --proto_path=. \
	    --pyi_out=. --python_out=. --grpc_python_out=. \
		p4/v1/p4data.proto
	python3 -m grpc_tools.protoc --proto_path=. \
	    --pyi_out=. --python_out=. --grpc_python_out=. \
		p4/v1/p4runtime.proto

.PHONY: proto 