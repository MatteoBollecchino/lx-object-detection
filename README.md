<p align="center">
<img src="./assets/images/dtlogo.png" alt="Duckietown Logo" width="50%">
</p>

# **Learning Experience (LX): Object Detection**

# About these activities

This learning experience will take you through the process of collecting data, automatically annotating it, 
and using this to train a neural network to perform object detection using the robot's camera image. We will then use this trained model
to ensure that we don't run over any duckie pedestrians in Duckietown. 
We will use one of the most popular object detection neural networks, called [YOLO (v11)](https://docs.ultralytics.com/models/yolo11/).
You will also have to integrate this trained model into a feedback controller so that we don't run over duckies. 
For now, we will just stop whenever an object (duckie) is detected in the road. 

This learning experience is provided by the Duckietown team and can be run on Duckiebots. Visit us at the 
[Duckietown Website](https://www.duckietown.com) for more learning materials, documentation, and demos.

For guided setup instructions, lecture content, and more related to this LX, 
see [our Self-Driving Cars with Duckietown MOOC on EdX](https://learning.edx.org/course/course-v1:ETHx+DT-01x+1T2025/home).

## Notes on Additional Accounts that you will require

**NOTE 1**: This LX will require you to have a Google account (we will use [Google Colab](https://colab.research.google.com/) and this will
require uploading data to your [Google Drive](https://drive.google.com/drive/)). 

**NOTE 2**: You will also need an account for [Hugging Face](https://huggingface.co). You can click the `Sign Up` button on the top right to create an account. Feel free to join the `Duckietown` organization when you get the verification step!

**NOTE 3**: In order to use the SAM3 model, you will have to request access by [filling out the request form](https://huggingface.co/facebook/sam3). This can take a few minutes for approval so if you do it now you will be approved by the time you get to the auto-labelling part. 

# Instructions

**(If not already done) Clone this repository**

The recommended way to use this repository is to make a fork and then clone that fork. 

This can be done through the GitHub web interface. However, you are also free to simply clone this repository and get started. 

Example instructions to fork a repository and configure to pull from upstream can be found in the 
[duckietown-lx repository README](https://github.com/duckietown/duckietown-lx/blob/mooc2022/README.md).


## 1. Make sure your LX is up-to-date

Update your exercise definition and instructions,

    git remote add upstream git@github.com:duckietown/lx-object-detection
    git pull upstream ente

## 2. Make sure your system is up-to-date

- 💻 This is an `ente` learning experience (note the branch name). Make sure your Duckietown Shell is set to an `ente` profile 
- (and not, e.g., a `daffy` one). You can check your current distribution with

    dts profile list

  To switch to an ente profile, follow the [Duckietown Manual DTS installation instructions](https://docs.duckietown.com/ente/duckietown-manual/10-setup/02-software/duckietown-shell-dts-installation.html#dt-account-switch-profile).


- 💻 Always make sure your Duckietown Shell is updated to the latest version: `pipx upgrade duckietown-shell` (see the [installation instructions](https://github.com/duckietown/duckietown-shell))

- 💻 Update the shell commands: `dts update`

- 💻 Update your laptop/desktop: `dts desktop update`

- 🚙 Update your Duckiebot: `dts duckiebot update ROBOT_NAME` (where `ROBOT_NAME` is the name of your Duckiebot - real or virtual.)

**Note**: if your virtual robot hangs indefinitely when you try to update it, you can try to restart it with:

    dts duckiebot virtual restart ROBOT_NAME


## 3. Work on the exercise

### Launch the code editor

#### SSL certificate

If you have not done so already, set up your local SSL certificate needed to run the learning experience editor with:

    sudo apt install libnss3-tools
    dts setup mkcert


Open the code editor by running the following command,

```
dts code editor
```

**Optional: local GPU acceleration for training**

If you want to train the model using your local machine's GPU (instead of Google Colab), you need to install the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) on your machine first. Once installed, launch the editor with GPU access enabled:

```
dts code editor --gpus all
```

This allows the training notebook to see your local GPU(s), so that it can run on your machine's GPU. If you do not have a GPU on your machine, skip this step.

Wait for a URL to appear on the terminal, then click on it or copy-paste it in the address bar
of your browser to access the code editor. The first thing you will see in the code editor is
this same document, you can continue there.

**NOTE**: if you are running Duckietown inside a devcontainer, make sure to [install the certificate for your host machine as well](https://docs.duckietown.com/ente/duckietown-manual/10-setup/setup-devcontainer.html#dts-code-run). 


### Walkthrough of notebooks

**NOTE**: You should be reading this from inside the code editor in your browser.

Inside the code editor, use the navigator sidebar on the left-hand side to navigate to the
`notebooks` directory and open the first notebook.

Follow the instructions on the notebook and work through the notebooks in sequence.

Once you have completed all the notebooks, follow the instructions below to test your code.


### Testing with the Duckiematrix

To test your code in the Duckiematrix you will need a virtual robot. You can create one with the command:

```
dts duckiebot virtual create --type duckiebot --configuration DB21J ROBOT_NAME
```

where `ROBOT_NAME` is the hostname. It can be anything you like, with [some constraints](https://docs.duckietown.com/ente/duckietown-manual/10-setup/03-duckiebot/flashing-sd-card-duckiebot-initialization-complete.html). Make sure to remember your robot (host)name for later.

Then you can start your virtual robot with the command:

```
dts duckiebot virtual start ROBOT_NAME
```

You should see it with a status `Booting` and finally `Ready` if you look at `dts fleet discover`: 

```
     | Hardware |   Type    | Model |  Status  | Hostname 
---  | -------- | --------- | ----- | -------- | ---------
ROBOT_NAME |  virtual | duckiebot | DB21J |  Ready   | ROBOT_NAME.local
```

Now that your virtual robot is ready, you can start the Duckiematrix. From a terminal in this exercise directory that you 
cloned do:

```
dts code start_matrix
```

You should see the Unity-based Duckiematrix simulator start up. The startup screen will look like:

![duckiematrix_start](assets/images/duckiematrix-start.png)

Your Duckiebot is at the start of a long straightaway with duckies crossing the road. 

From here you can click anywhere on the window and click [ENTER] to make it become active. 
From here you can move the duckie towards the Duckiebot with the 'w', 'a', 's', and 'd' keys or you can move the 
camera angle to view the Duckiebot with the mouse. If you are close enough to your Duckiebot, you can jump on with the 'E' key, 
which should look like

![duckiematrix_riding](assets/images/duckiematrix-riding.png)

You can then you can drive the Duckiebot around with the 'w', 'a', 's', and 'd' keys (which will be useful later for data collection).

If you get very lost from the road and you want to come back, you can do so with the 'R' key. 

You can also switch to a top-down (overhead) view with the 'V' key.


### Building your code

You can build your code with 

```
dts code build -R ROBOT_NAME [--local]
```

This will build a docker image with your code compiled inside. 

If `ROBOT_NAME` is a **real** Duckiebot, the image is built on the Duckiebot itself. This works, but it is slow
(the robot has to download and install all the dependencies). Add the `--local` flag to build the image on your
laptop instead: this is the recommended (and much faster) option. The flag is not needed for a virtual robot.


### 💻 Testing 


To test your code by running:

```
dts code workbench [-m] -R ROBOT_NAME [--local]
```

You should include the `-m` if `ROBOT_NAME` is a virtual robot to indicate that you are running in the Duckiematrix.

If `ROBOT_NAME` is a **real** Duckiebot, the object detector runs on the robot's CPU. This works, but it is slow:
one frame costs roughly 60 ms of CPU time per core, so expect only a few frames per second on a Jetson Nano.
Add the `--local` flag to run the code on your laptop instead (your laptop talks to the Duckiebot over the network):
this is faster and it is the recommended option. Use the same choice (`--local` or not) for `build` and `workbench`.


However, before you can test you will need to:

 - Collect data
 - Annotate that data (automatically)
 - Train your object detection model
 - Export your model


To get started you can proceed to the [first notebook](./notebooks/01-CNN/cnn.ipynb), an optional introduction to neural networks that you can run either directly in the editor ([intro_to_nn.ipynb](./notebooks/01-CNN/intro_to_nn.ipynb), recommended) or on Google Colab.

## Credits

The previous (daffy) version of this LX was largely written by [Charlie Gauthier](https://velythyl.github.io/). 

This updated (ente) version was largely written by [Shima Shahfar](https://ca.linkedin.com/in/shima-shahfar).
