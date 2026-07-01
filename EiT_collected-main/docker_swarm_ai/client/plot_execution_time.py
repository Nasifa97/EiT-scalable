import os
import re
import matplotlib.pyplot as plt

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

def gather_data(base_dir, test_folders=None):
    """Recursively gathers data from execution_time.log files, optionally filtered by test folders."""
    data = {}
    for root, _, files in os.walk(base_dir):
        if 'execution_time.log' in files:
            log_path = os.path.join(root, 'execution_time.log')
            parsed_data = parse_execution_time_log(log_path)
            if parsed_data:
                test_name = os.path.basename(os.path.dirname(root))
                if test_folders and test_name not in test_folders:
                    continue
                number_of_runs, execution_time = parsed_data
                if test_name not in data:
                    data[test_name] = []
                data[test_name].append((number_of_runs, execution_time))

    # Sort the data for each test by number of runs
    for test_name in data:
        data[test_name].sort(key=lambda x: x[0])

    return data

def plot_data(data, output_file):
    """Plots the gathered data and saves it as a PDF."""
    plt.figure(figsize=(12, 4))

    # Sort the test names alphabetically for ordered legends
    sorted_data = {key: data[key] for key in ['NoOfWorkers3', 'NoOfWorkers6', 'NoOfWorkers9', 'NoOfWorkers12'] if key in data}

    for test_name, runs_times in sorted_data.items():
        runs, times = zip(*runs_times)
        plt.plot(runs, times, label=test_name)

    plt.title('Execution Time vs Number of Clients launched concurrently')
    #plt.ylim(0, 3)
    plt.xlabel('Number of Clients')
    plt.ylabel('Execution Time (seconds)')
    plt.legend()
    plt.grid(True)
    plt.savefig(output_file, format='pdf')
    plt.savefig(output_file.replace('.pdf', '.png'), format='png')
    print(f"Plot saved as {output_file}")

def main():
    base_dir = 'results'  # Update this to the base directory containing your test results
    output_file = 'execution_time_plot.pdf'  # Output PDF file
    test_folders = ['NoOfWorkers3', 'NoOfWorkers6', 'NoOfWorkers9', 'NoOfWorkers12']  # Specify test folders to include, or set to None for all
    data = gather_data(base_dir, test_folders)
    plot_data(data, output_file)

if __name__ == '__main__':
    main()
