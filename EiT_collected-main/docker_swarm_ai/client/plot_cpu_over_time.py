import os
import re
import matplotlib.pyplot as plt
import numpy as np

def parse_execution_time_log(file_path):
    """Parses the execution_time.log file and extracts execution time and number of runs."""
    with open(file_path, 'r') as file:
        content = file.read()
        execution_time_match = re.search(r'Total time for Python script execution: ([\d\.]+) seconds', content)
        number_of_runs_match = re.search(r'Number of runs: (\d+)', content)

        if execution_time_match and number_of_runs_match:
            execution_time = float(execution_time_match.group(1))
            number_of_runs = int(number_of_runs_match.group(1))
            return number_of_runs, execution_time
        else:
            return None

def parse_docker_stats_log_with_time(file_path):
    """Parses the docker_stats.log file and extracts time and CPU usage data for each worker."""
    times = []
    workers_cpu_usages = []
    with open(file_path, 'r') as file:
        for line in file:
            parts = line.strip().split('\t')
            if len(parts) > 1:  # Ensure there are multiple columns (one for time and workers)
                try:
                    times.append(int(parts[0]))
                    cpu_usages = [float(value) for value in parts[1:]]
                    workers_cpu_usages.append(cpu_usages)
                except ValueError:
                    pass
    # Transpose to organize by worker and associate times
    return times, list(map(list, zip(*workers_cpu_usages))) if workers_cpu_usages else ([], [])

def find_highest_client_test_per_main_test(base_dir):
    """Finds the highest client test for each main test directory."""
    main_tests = {}
    for root, dirs, files in os.walk(base_dir):
        if 'execution_time.log' in files:
            execution_time_path = os.path.join(root, 'execution_time.log')
            test_info = parse_execution_time_log(execution_time_path)
            if test_info:
                number_of_clients, _ = test_info
                main_test_name = os.path.basename(os.path.dirname(root))
                if main_test_name not in main_tests or main_tests[main_test_name][1] < number_of_clients:
                    main_tests[main_test_name] = (root, number_of_clients)
    return main_tests

def plot_highest_client_tests_cpu_usage(base_dir, output_dir):
    """Plots the CPU usage for the highest client test of each main test."""
    highest_tests = find_highest_client_test_per_main_test(base_dir)
    if not highest_tests:
        print("No valid tests found.")
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for main_test_name, (test_path, number_of_clients) in highest_tests.items():
        plt.figure(figsize=(12, 8))

        for node in os.listdir(test_path):
            node_path = os.path.join(test_path, node)
            docker_stats_path = os.path.join(node_path, 'docker_stats.log')
            if os.path.exists(docker_stats_path):
                times, workers_cpu_usages = parse_docker_stats_log_with_time(docker_stats_path)
                for worker_id, worker_cpu in enumerate(workers_cpu_usages):
                    plt.plot(times, worker_cpu, label=f"{node} - Worker {worker_id + 1}")

        plt.title(f'CPU Usage Over Time for {main_test_name} (Highest Clients: {number_of_clients})')
        plt.xlabel('Time (s)')
        plt.ylabel('CPU Usage (%)')
        plt.legend()
        plt.grid(True)
        output_file = os.path.join(output_dir, f'{main_test_name}_highest_clients_cpu_usage.pdf')
        plt.savefig(output_file, format='pdf')
        plt.close()
        print(f"Plot for {main_test_name} (Highest Clients: {number_of_clients}) saved as {output_file}")

def main():
    base_dir = 'results'  # Update this to the base directory containing your test results
    output_dir = 'highest_clients_cpu_usage_plots'  # Directory to save CPU usage plots for highest client tests

    plot_highest_client_tests_cpu_usage(base_dir, output_dir)

if __name__ == '__main__':
    main()