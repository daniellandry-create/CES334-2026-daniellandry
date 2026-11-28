# Group B Mesh Networking Log

Ryan Fernandes and Daniel Landry

## Overview

Our group was generally in charge of the propagation of messages, being careful to avoid network flooding through over-propagation. Before writing any code, we needed to determine our policy for propagating messages:

- We used the recommended `msg_t` data structure as a starting point. Particularly, we worked to understand `ttl` and `seq`, particularly why both are needed rather than one or another
- From there, we needed to figure out how we would handle multiple messages arriving at once. This could mess up a sequence number-based approach, since a higher sequence number could "beat out" a lower sequence number, making it seem as though the lower one was already received and processed
- Eventually, we decided to use a sliding window approach to not just track the most recent sequence number received, but also the past `N` numbers, along with a boolean describing whether or not we had seen a message with that `seq` value
- The sliding window helped us to be more resilient against multiple messages being sent/arriving at the same time
- Lastly, we needed to figure out how to deal with integer overflow and ESP32s rebooting
- After some disproven ideas, we reached the conclusion that it was easiest to treat integer overflow and ESP32 reboot as the same issue with regards to sequence numbers, since both reset `seq` at the source to 0
- In order to guard against this, we relied on a "random key," similar to a random session ID, which was near-guaranteed to change when an ESP32 rebooted. This way, we knew when a `seq` of 0 was from a reboot/overflow, rather than an old message received later

After determining a policy that guarded against network flooding (by near-guaranteeing propagation of messages only once), we needed to figure out the logging, including what data needed to be saved"

- This was difficult due to the note in the spec that had us consider what should happen when a node left a pod and then later re-entered. In our opinion, there didn't need to be a cache of messages that should be forwarded to the node, as the timeout for LED display on any button press would likely have already expired by the time the node re-entered. Additionally, this would be very technically expensive to implement
- We decided not to worry about nodes re-entering the network and instead made a best-effort policy to get logs back to nodes through delivery reports, since logs were not as crucial as button presses. Delivery reports needed to be sent so that nodes knew which other nodes their button press messages reached (required by the spec)
- The exact requirements for logging were left a bit ambiguous in the spec, so we decided that each node should save the details of all button press messages it receives (up to a limiting number), as well as all button press mesasges it sends and which nodes receive them
- In the spec, it was suggested that TTL could determine how far the nodes were from each other. In reality, the number of "hops" needed could depend heavily on obstacles in the way of nodes, as well as a number of other factors. It was still an interesting metric, but it was not an exact proxy for distance

Having finalized our plan, we moved on to coding:

- Having ESP32s instead of Arduinos was nice, since there was enough RAM to use malloc in C++. We relied on this since our policy required linked lists and dynamic allocation of messages in buffers
- One thing that we had to learn through research was about ESP32's Free Real-Time Operating System (FreeRTOS), and how the WIFI functionality and message handler (used by ESPNOW) runs on a different core than `setup()` and `loop()`. Because of this, sharing data structures can lead to race conditions and multithreading bugs, so we had to use the built-in `xQueue` from FreeRTOS to buffer messages and process them in the main loop
- Overall, there was a lot of code to be written for the propagation of messages, and handling the data structures/procedures for logging complicated this even more. If we had more time, we could definitely clean up our approach, particularly with how logs are created and managed

Once we finished our draft of the code, we merged the code with that of the other teams

- We managed the entry point for button messages (since they needed to be propagated), so we left a placeholder handler for local button message logic (turning the LED to the correct color)
- We wanted to send messages multiple times for redundancy, but this would require schedule-sending messages, rather than broadcasting them immediately. This had not been implemented, so we had to abandon this
- We also had to recombine `msg_t` data structures with everyone else, but this wasn't much work

Finally, we tested the pods in the field:

- Luckily, there weren't many bugs that we could tell with the propagation code, nor the logs code
- No one was in charge of how we wanted to display the logs (printing them through Serial, printing them immediately, etc), so we had to write this right before the demo

## What was useful

- The sample `msg_t` data structure was **very** useful, even though we ended up expanding beyond it. Particularly, the `ttl` and `seq` fields were helpful for getting us thinking about the right things for our propagation policy
- The reminders about network flooding were helpful to think about. This is something that we likely would not have immediately recognized as an issue
- The recommendations about broadcasting using the special MAC address and tips about using ESPNOW were useful and pointed us in the right direction

## What was confusing

- The specification about logging was a bit confusing, particularly with what needed to be logged, how long it needed to persist, when it needed to be displayed, etc
- The reason why both `ttl` and `seq` were needed was confusing at first. This could be clarified
- The note about nodes leaving and re-entering the group was unnecessarily complicated for this application, in our opinion. Since the effect of button presses are short-lived (an LED turning on for one second), there is not much need for messages to be buffered and re-sent
- There was no clarification on if we needed to guarantee reception, or if we just needed a best-effort policy. In the end, we opted for a best-effort policy, but we would have made the policy more/less complex depending on how reliable we knew it needed to be
- It was difficult to come up with a suitable policy to handle nodes turning on and off. We came up with the "random key" policy to solve this, but some more guidance on how this is typically solved could make it more approachable
- The delegation of tasks between teams was not fully clear. In the end, no one ended actually writing a function to send messages (we had to implement this in lab), and no one created a plan for what needed to be logged and how the logs would be displayed. Adding these more clearly to the tasks of other teams could be useful
    - Also, in the future, creating some sort of intermediate deliverable to ensure that teams have a full plan before splitting off into individual work could be useful. We certainly did not have this before we broke off
- Overall, this part of the mesh networking project took us an extra 8 hours to complete outside of the provided class time. This type of project likely requires more time in class if it is meant to be completed exclusively there. It was also difficult since most of us were using ESP32s for our Module 4 projects and didn't want to move them back and forth between two different breadboards to work on both projects at once

## Potential improvements

- The logging approach, data structures, etc. can definitely be cleaned up. What might be best is to have all pods accumulate logs the best they can and then have a separate "sync logs" signal that can propagate through a network and return logs to a single source node. This message could require acknowledgements, so that we can ensure all logs are synced (more expensive to do on the fly)
- The code can be cleaned up. There are many nested layers of helper functions and poor naming
- Implementing message scheduling would be nice. This is not currently done and means that we cannot send multiple messages for redundancy
- In a perfect world, acknowledgements (via delivery reports) and timeouts could be used to give a "better" effort towards the goal that all detected neighbors from the heartbeat receive messages that a source node sends/propagates. In reality, this might be too expensive and flood the network
- Doing tests to understand how many messages "flood" the network and what this actually looks like (what bugs it creates) would be very nice. However, given how much work Group B already had with the normal propagation and logging functionality, this should probably only be added as a task if there is more time to do it