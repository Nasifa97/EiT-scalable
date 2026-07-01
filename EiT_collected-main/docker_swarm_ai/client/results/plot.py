import matplotlib.pyplot as plt
import numpy as np

# refactor histogram plot that takes data
def plot_histogram(data, title):
    mean_data = np.mean(data)
    median_data = np.median(data)
    max_data = np.max(data)
    min_data = np.min(data)
    std_data = np.std(data)
    print("Mean data: ", mean_data)
    print("Median data: ", median_data)
    print("Max data: ", max_data)
    print("Min data: ", min_data)
    print("Std data: ", std_data)
    plt.hist(data, bins=30)
    plt.xlabel("data (ms)")
    plt.ylabel("Frequency")
    plt.title(title)
    stats_text = (
        f"Mean data: {mean_data:.2f} ms\n"
        f"Median data: {median_data:.2f} ms\n"
        f"Max data: {max_data:.2f} ms\n"
        f"Min data: {min_data:.2f} ms\n"
        f"Std data: {std_data:.2f} ms"
    )
    plt.text(0.95, 0.95, stats_text, verticalalignment='top', horizontalalignment='right',
             transform=plt.gca().transAxes, bbox=dict(facecolor='white', alpha=0.5))
    plt.grid()
    plt.savefig(f"{title}.png")
    plt.show()

def load_data(filename):
    intermediate_array = []
    with open(filename) as f:
        lines = f.readlines()
        for line in lines:
            intermediate_array.append(np.fromstring(line.strip("[]"), dtype=float, sep=' '))
    f.close()
    return np.array(intermediate_array)

# make it a funcction that take a file as argument
def plot_latency(filename, title):
    intermediate_array = load_data(filename)

    compute_time = intermediate_array[:, 6]
    total_time = intermediate_array[:, 7]
    latency = total_time - compute_time

    # Compute latency statistics
    plot_histogram(latency, title)

def plot_filesize(filename):
    data = np.loadtxt(filename)
    plt.hist(data, bins=30)
    plt.show()

def plot_total_time(filename, title):
    intermediate_array = load_data(filename)

    total_time = intermediate_array[:, 7]
    print(total_time)

    # remove the larges value
    total_time = np.sort(total_time)
    print(total_time)
    total_time = total_time[:-1]

    # Compute total time statistics
    plot_histogram(total_time, title)
    
def plot_comute_time(filename, title):
    intermediate_array = load_data(filename)

    compute_time = intermediate_array[:, 6]
    print(compute_time)

    # remove the larges value
    compute_time = np.sort(compute_time)
    print(compute_time)
    compute_time = compute_time[:-1]

    # Compute compute time statistics
    plot_histogram(compute_time, title)

filename1 = "Latency_test_direct_access/Latency_test_direct_access.txt"
filename2 = "Latency_test_pi_access/Latency100Imagesresults.txt"
filename3 = "Latency_test_one_worker_docker_swarm/Latency100ImagesDockerDirect1worker.txt"

""" plot_latency(filename1, "Direct Access, ethernet")
plot_latency(filename2, "Pi wifi")
plot_latency(filename3, "Docker swarm, ethernet") """

""" plot_total_time(filename1, "Total time Direct Access, ethernet")
plot_total_time(filename2, "Total time Pi wifi")
plot_total_time(filename3, "Total time Docker swarm, ethernet") """

plot_comute_time(filename1, "Compute time Direct Access, ethernet")
plot_comute_time(filename2, "Compute time Pi wifi")
plot_comute_time(filename3, "Compute time Docker swarm, ethernet")
#plot_filesize("../../../datasets/coco/output.txt")