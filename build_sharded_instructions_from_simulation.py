"""Construct a dataset using user simulator utterances as sharded instructions."""

import argparse
import json
import copy

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--original_dataset_file", type=str, default="data/sharded_instructions_600.json", help="Original dataset file to use")
    parser.add_argument("--simulation_dataset_file", type=str, default="logs/math/sharded/sharded_math_Qwen_Qwen3.8-27B.jsonl", help="Simulation dataset file to use")
    parser.add_argument("--output_file", type=str, default="data/sharded_instructions_from_simulation.json", help="Output file for the constructed dataset")
    args = parser.parse_args()

    # Load the original dataset
    with open(args.original_dataset_file, "r") as f:
        original_dataset = json.load(f)

    # Load the simulation dataset
    with open(args.simulation_dataset_file, "r") as f:
        simulation_dataset = [json.loads(line) for line in f]

    # Create a mapping from task_id to the original sample
    original_samples_dict = {sample["task_id"]: sample for sample in original_dataset}

    # Construct the new dataset using user simulator utterances
    new_dataset = []
    for sim_entry in simulation_dataset:
        task_id = sim_entry["task_id"]
        if task_id in original_samples_dict:
            original_sample = original_samples_dict[task_id]
            # Create a new sample with the user simulator utterances as sharded instructions
            new_shards = []
            shard_id = 1
            for message in sim_entry["trace"]:
                if message["role"] == "user":
                    new_shards.append({"shard_id": shard_id, "shard": message["content"]})
                    shard_id += 1
            new_sample = copy.deepcopy(original_sample)
            new_sample["shards"] = new_shards
            new_dataset.append(new_sample)
    
    # Save the new dataset to the output file
    with open(args.output_file, "w") as f:
        json.dump(new_dataset, f, indent=4)

if __name__ == "__main__":
    main()