#!/bin/bash

# Check if the number of arguments is correct
if [ $# -ne 5 ]; then
  echo "Usage: $0 id name task image_no url"
  exit 1
fi

# Assign the command-line arguments to variables
id=$1
name=$2
task=$3
image_no=$4
url=$5

# Generate the JSON payload
json_payload="{\"id\": \"$id\",\"name\": \"$name\",\"task\": \"$task\", \"image_no\": \"$image_no\", \"url\": \"$url\"}"

# Print the JSON payload
echo "$json_payload"

mosquitto_pub -h 51.222.84.239 -t topic/fullme -m "$json_payload" -r

