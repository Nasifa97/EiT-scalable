import os
import numpy as np
import re
import matplotlib.pyplot as plt

def parse_results_file(results_file):
    """Parse a resultsX.txt file and compute the latency."""
    with open(results_file, 'r') as f:
        line = f.readline().strip()
        values = list(map(float, line.strip("[]").split()))
        if len(values) >= 2:
            return abs(values[-1])
            #return abs(values[-1] - values[-2])
    return None

def parse_execution_time_log(file_path):
    """Parse execution_time.log to extract the number of clients."""
    with open(file_path, 'r') as file:
        content = file.read()
        number_of_runs_match = re.search(r'Number of runs: (\d+)', content)
        if number_of_runs_match:
            return int(number_of_runs_match.group(1))
    return None

def exclude_outliers(latencies):
    """Exclude outliers from a list of latencies using the IQR method."""
    q1 = np.percentile(latencies, 25)
    q3 = np.percentile(latencies, 75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    return [latency for latency in latencies if lower_bound <= latency <= upper_bound]

def gather_data(base_dir, test_folders):
    """Gather latency data grouped by the number of clients."""
    data = {}
    for test_folder in test_folders:
        test_dir = os.path.join(base_dir, test_folder)
        if not os.path.isdir(test_dir):
            print(f"Test folder {test_folder} not found. Skipping.")
            continue

        print(f"Processing test folder: {test_folder}")
        for timestamp_folder in os.listdir(test_dir):
            timestamp_dir = os.path.join(test_dir, timestamp_folder)
            if os.path.isdir(timestamp_dir):
                for file_name in os.listdir(timestamp_dir):
                    if file_name.startswith("results") and file_name.endswith(".txt"):
                        results_file = os.path.join(timestamp_dir, file_name)
                        exec_time_file = os.path.join(timestamp_dir, "execution_time.log")

                        # Parse files
                        if os.path.isfile(results_file) and os.path.isfile(exec_time_file):
                            latency = parse_results_file(results_file)
                            num_clients = parse_execution_time_log(exec_time_file)

                            if num_clients is not None and latency is not None:
                                if test_folder not in data:
                                    data[test_folder] = []
                                data[test_folder].append((num_clients, latency))

    # Sort data by the number of clients for each test
    for test_name in data:
        data[test_name].sort(key=lambda x: x[0])

    return data

def plot_data(data, output_file, test_folder_map):
    """Plot the gathered data and save it as a PDF and PNG."""
    plt.figure(figsize=(12, 4))

    # Remap test folder names to their legends
    remapped_data = {test_folder_map.get(key, key): data[key] for key in data}

    for test_name, runs_latencies in remapped_data.items():
        runs, latencies = zip(*runs_latencies)
        filtered_latencies = {run: exclude_outliers([latency for r, latency in runs_latencies if r == run]) for run in set(runs)}
        mean_latencies = [np.mean(filtered_latencies[run]) if filtered_latencies[run] else None for run in runs]
        plt.plot(runs, mean_latencies, label=test_name)

    plt.title('Mean Latency vs Number of Clients')
    plt.xlabel('Number of Clients')
    plt.ylabel('Mean Latency [ms]')
    plt.legend()
    plt.grid(True)
    plt.savefig(output_file, format='pdf')
    plt.savefig(output_file.replace('.pdf', '.png'), format='png')
    print(f"Plot saved as {output_file}")

def main():
    base_dir = 'results'  # Update this to the base directory containing your test results
    output_file = 'latency_plot.pdf'  # Output PDF file
    test_folders = ['log3', 'log6', 'log9', 'log12']  # Specify test folders

    # Map folder names to desired legend names
    test_folder_map = {
        'log3': 'NoOfWorkers3',
        'log6': 'NoOfWorkers6',
        'log9': 'NoOfWorkers9',
        'log12': 'NoOfWorkers12'
    }

    data = gather_data(base_dir, test_folders)
    plot_data(data, output_file, test_folder_map)

if __name__ == "__main__":
    main()