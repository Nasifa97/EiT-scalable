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

def parse_docker_stats_log(file_path):
    """Parses the docker_stats.log file and extracts CPU usage data for each worker."""
    workers_cpu_usages = []
    with open(file_path, 'r') as file:
        for line in file:
            parts = line.strip().split('\t')
            if len(parts) > 1:  # Ensure there are multiple columns (one for each worker)
                try:
                    cpu_usages = [float(value) for value in parts[1:]]
                    workers_cpu_usages.append(cpu_usages)
                except ValueError:
                    pass
    # Transpose to organize by worker
    return list(map(list, zip(*workers_cpu_usages))) if workers_cpu_usages else []

def gather_worker_cpu_usage(base_dir):
    """Gathers mean CPU usage data (above 25%) for each worker from docker_stats.log files."""
    test_cpu_data = {}
    for root, dirs, files in os.walk(base_dir):
        for subdir in dirs:
            subdir_path = os.path.join(root, subdir)
            docker_stats_path = os.path.join(subdir_path, 'docker_stats.log')
            execution_time_path = os.path.join(os.path.dirname(subdir_path), 'execution_time.log')
            if os.path.exists(docker_stats_path) and os.path.exists(execution_time_path):
                test_name = os.path.basename(os.path.dirname(os.path.dirname(subdir_path)))
                node_name = f"Node{dirs.index(subdir) + 1}"
                workers_cpu_usages = parse_docker_stats_log(docker_stats_path)
                number_of_clients, _ = parse_execution_time_log(execution_time_path)
                if test_name not in test_cpu_data:
                    test_cpu_data[test_name] = {}
                if node_name not in test_cpu_data[test_name]:
                    test_cpu_data[test_name][node_name] = {}
                for worker_id, worker_cpu in enumerate(workers_cpu_usages):
                    above_25_cpu = [cpu for cpu in worker_cpu if cpu > 25]
                    mean_above_25_cpu = np.mean(above_25_cpu) if above_25_cpu else 0
                    if f"Worker {worker_id + 1}" not in test_cpu_data[test_name][node_name]:
                        test_cpu_data[test_name][node_name][f"Worker {worker_id + 1}"] = []
                    test_cpu_data[test_name][node_name][f"Worker {worker_id + 1}"].append((number_of_clients, mean_above_25_cpu))
    return test_cpu_data

def plot_worker_cpu_usage(test_cpu_data, output_dir):
    """Plots the Mean CPU usage per worker for each test and saves them as PDFs."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for test_name, nodes_data in test_cpu_data.items():
        plt.figure(figsize=(10, 6))
        for node_name, workers_data in nodes_data.items():
            for worker_name, usage_data in workers_data.items():
                usage_data.sort(key=lambda x: x[0])  # Sort by number of clients
                clients, mean_usages = zip(*usage_data)
                plt.plot(clients, mean_usages, label=f"{node_name} - {worker_name}")

        plt.title(f'Mean CPU Usage for Test: {test_name}')
        plt.xlabel('Number of Clients')
        plt.ylabel('Mean CPU Usage (%)')
        plt.legend(loc='lower right', ncol=3)
        plt.grid(True)
        output_file = os.path.join(output_dir, f'{test_name}_cpu_usage.pdf')
        plt.savefig(output_file, format='pdf')
        # also as a png
        plt.savefig(output_file.replace('.pdf', '.png'), format='png')
        plt.close()
        print(f"CPU usage plot for {test_name} saved as {output_file}")

def main():
    base_dir = 'results'  # Update this to the base directory containing your test results
    worker_cpu_output_dir = 'worker_cpu_plots'  # Directory to save CPU usage plots per worker

    test_cpu_data = gather_worker_cpu_usage(base_dir)
    plot_worker_cpu_usage(test_cpu_data, worker_cpu_output_dir)

if __name__ == '__main__':
    main()