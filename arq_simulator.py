import random
import os
import sys

class ARQSimulator:
    def __init__(self):
        self.MAX_SEQ = 63  # Maximum sequence number
        self.WINDOW_SIZE = 32  # For both Go-Back-N and Selective-Repeat
        self.FRAME_SIZE = 1200  # Maximum frame size in bytes
        self.output_buffer = [] # Buffer to collect all simulation log output
        
    def log(self, message):
        """Append a message to the internal output buffer."""
        # Also print to console for real-time visibility during simulation run, 
        # but the request was to output to file, so the main output logic is 
        # decoupled and happens later in the 'run' method.
        self.output_buffer.append(message)
        
    def read_file(self, filename):
        """Read the input file and return its content"""
        try:
            with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except FileNotFoundError:
            raise Exception(f"Error: File '{filename}' not found!")
        except Exception as e:
            raise Exception(f"Error reading file: {str(e)}")
    
    def chop_into_frames(self, data):
        """Split data into frames of maximum FRAME_SIZE bytes"""
        frames = []
        for i in range(0, len(data), self.FRAME_SIZE):
            frames.append(data[i:i + self.FRAME_SIZE])
        return frames
    
    def generate_lost_frames(self, total_frames):
        """Randomly select 5% of frames as lost frames"""
        num_lost = max(1, int(total_frames * 0.05))  # At least 1 frame
        lost_frames = random.sample(range(total_frames), num_lost)
        return sorted(lost_frames)
    
    def get_seq_num(self, frame_num):
        """Calculate sequence number for a frame"""
        return frame_num % (self.MAX_SEQ + 1)
    
    def get_ack_num(self, seq_num):
        """Calculate ACK number (next expected sequence)"""
        return (seq_num + 1) % (self.MAX_SEQ + 1)
    
    def go_back_n(self, frames, lost_frames):
        """Simulate Go-Back-N ARQ"""
        self.log(f"\nGo-Back-N ARQ (Window Size = {self.WINDOW_SIZE}; Sequence Number 0 to {self.MAX_SEQ})")
        self.log("=" * 70)
        
        total_frames = len(frames)
        lost_set = set(lost_frames)
        
        frame_num = 0  # Current frame being processed
        
        while frame_num < total_frames:
            seq_num = self.get_seq_num(frame_num)
            
            if frame_num in lost_set:
                # Frame is lost
                self.log(f"Frame {frame_num}: Seq No. {seq_num} (Loss) -")
                
                # Simulate receiving 3 duplicate ACKs
                if frame_num > 0:
                    prev_ack = self.get_ack_num(self.get_seq_num(frame_num - 1))
                    for dup in range(3):
                        self.log(f"         Received ACK {prev_ack} (Duplicate {dup + 1})")
                
                # Retransmit this frame and all subsequent frames in window
                self.log(f"         3 Duplicate ACKs received! Retransmitting from Frame {frame_num}...")
                
                # Find end of current window
                window_end = min(frame_num + self.WINDOW_SIZE, total_frames)
                
                # Retransmit the lost frame
                self.log(f"Frame {frame_num}: Seq No. {seq_num} (Retransmit) ACK {self.get_ack_num(seq_num)}")
                lost_set.remove(frame_num)
                
                # Continue with next frames (they would have been sent but need ACK from lost frame first)
                frame_num += 1
                
                # Show a few more frames after retransmission
                count = 0
                while frame_num < window_end and count < 3:
                    seq = self.get_seq_num(frame_num)
                    if frame_num not in lost_set:
                        self.log(f"Frame {frame_num}: Seq No. {seq} (Retransmit) ACK {self.get_ack_num(seq)}")
                        frame_num += 1
                        count += 1
                    else:
                        break
            else:
                # Frame is successfully transmitted
                ack_num = self.get_ack_num(seq_num)
                self.log(f"Frame {frame_num}: Seq No. {seq_num} ACK {ack_num}")
                frame_num += 1
        
        self.log("=" * 70)
        self.log("Transmission complete!\n")
    
    def selective_repeat(self, frames, lost_frames):
        """Simulate Selective-Repeat ARQ"""
        self.log(f"\nSelective-Repeat ARQ (Window Size = {self.WINDOW_SIZE}; Sequence Number 0 to {self.MAX_SEQ})")
        self.log("=" * 70)
        
        total_frames = len(frames)
        lost_set = set(lost_frames)
        
        frame_num = 0
        
        while frame_num < total_frames:
            seq_num = self.get_seq_num(frame_num)
            
            if frame_num in lost_set:
                # Frame is lost
                self.log(f"Frame {frame_num}: Seq No. {seq_num} (Loss) -")
                
                # Next frame detects out-of-order and sends NACK
                if frame_num + 1 < total_frames:
                    next_frame = frame_num + 1
                    next_seq = self.get_seq_num(next_frame)
                    # Use NACK (Negative Acknowledgment) to signal the missing frame
                    self.log(f"Frame {next_frame}: Seq No. {next_seq} NACK {seq_num}")
                    
                    # Immediately retransmit the lost frame
                    self.log(f"Frame {frame_num}: Seq No. {seq_num} (Retransmit) ACK {self.get_ack_num(seq_num)}")
                    lost_set.remove(frame_num)
                    
                    # Continue with the next frame (which was already sent above)
                    frame_num = next_frame + 1
                else:
                    # Lost frame at the end
                    self.log(f"Frame {frame_num}: Seq No. {seq_num} (Retransmit) ACK {self.get_ack_num(seq_num)}")
                    lost_set.remove(frame_num)
                    frame_num += 1
            else:
                # Frame is successfully transmitted
                ack_num = self.get_ack_num(seq_num)
                self.log(f"Frame {frame_num}: Seq No. {seq_num} ACK {ack_num}")
                frame_num += 1
        
        self.log("=" * 70)
        self.log("Transmission complete!\n")
    
    def run(self):
        """Main execution method, including user input and log file creation."""
        print("=" * 70)
        print("ARQ Flow Control Simulator")
        print("=" * 70)
        
        # 1. Get input filename
        while True:
            try:
                filename = input("\nWhat is the input file name? ")
                if not filename.strip():
                    print("Error: Filename cannot be empty!")
                    continue
                if not os.path.exists(filename):
                    # For demonstration purposes, create a dummy file if it doesn't exist.
                    # In a real scenario, this would just be an error.
                    print(f"File '{filename}' not found. Creating a dummy file for simulation...")
                    with open(filename, 'w') as f:
                        f.write("This is a test document for ARQ simulation.")
                        f.write("It must be large enough to generate several frames.")
                        f.write("A large text block here will ensure we have enough content.")
                        f.write("A" * 5000)
                        f.write("B" * 5000)
                    print(f"Dummy file created: '{filename}'.")
                break
            except KeyboardInterrupt:
                print("\n\nProgram interrupted by user. Exiting...")
                sys.exit(0)
        
        # 2. Get algorithm choice
        while True:
            try:
                choice = input("\nWhich flow control algorithm?\n(1: Go-Back-N ARQ or 2: Selective-Repeat ARQ): ")
                if choice not in ['1', '2']:
                    print("Error: Please enter 1 or 2!")
                    continue
                break
            except KeyboardInterrupt:
                print("\n\nProgram interrupted by user. Exiting...")
                sys.exit(0)
        
        try:
            # Read and process file
            self.log("\nReading file...")
            data = self.read_file(filename)
            
            # Chop into frames
            self.log("Chopping into frames...")
            frames = self.chop_into_frames(data)
            total_frames = len(frames)
            
            self.log(f"\nThe total number of frames to be transmitted is {total_frames}.")
            
            # Generate lost frames
            lost_frames = self.generate_lost_frames(total_frames)
            lost_str = ", ".join([f"Frame {f}" for f in lost_frames])
            self.log(f"The loss frames are {lost_str}.")
            
            # Run selected algorithm
            if choice == '1':
                self.go_back_n(frames, lost_frames)
            else:
                self.selective_repeat(frames, lost_frames)
                
            # 3. Get output filename and write log
            while True:
                try:
                    output_filename = input("\nWhat is the output log file name (e.g., arq_log.txt)? ")
                    if not output_filename.strip():
                        print("Error: Output filename cannot be empty!")
                        continue
                    break
                except KeyboardInterrupt:
                    print("\n\nProgram interrupted by user. Exiting...")
                    sys.exit(0)

            print(f"\nWriting simulation log to '{output_filename}'...")
            with open(output_filename, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.output_buffer))

            print(f"Successfully wrote {len(self.output_buffer)} lines to '{output_filename}'.")
            
        except KeyboardInterrupt:
            print("\n\nProgram interrupted by user. Exiting...")
            sys.exit(0)
        except Exception as e:
            print(f"\nError: {str(e)}")

if __name__ == "__main__":
    try:
        simulator = ARQSimulator()
        simulator.run()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Goodbye!")
        sys.exit(0)
