import random
import os
import sys

class ARQSimulator:
    def __init__(self):
        self.MAX_SEQ = 63  # Maximum sequence number
        self.WINDOW_SIZE = 32  # For both Go-Back-N and Selective-Repeat
        self.FRAME_SIZE = 1200  # Maximum frame size in bytes
        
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
        print(f"\nGo-Back-N ARQ (Window Size = {self.WINDOW_SIZE}; Sequence Number 0 to {self.MAX_SEQ})")
        print("=" * 70)
        
        total_frames = len(frames)
        lost_set = set(lost_frames)
        
        frame_num = 0  # Current frame being processed
        
        while frame_num < total_frames:
            seq_num = self.get_seq_num(frame_num)
            
            if frame_num in lost_set:
                # Frame is lost
                print(f"Frame {frame_num}: Seq No. {seq_num} (Loss) -")
                
                # Simulate receiving 3 duplicate ACKs
                if frame_num > 0:
                    prev_ack = self.get_ack_num(self.get_seq_num(frame_num - 1))
                    for dup in range(3):
                        print(f"         Received ACK {prev_ack} (Duplicate {dup + 1})")
                
                # Retransmit this frame and all subsequent frames in window
                print(f"         3 Duplicate ACKs received! Retransmitting from Frame {frame_num}...")
                
                # Find end of current window
                window_end = min(frame_num + self.WINDOW_SIZE, total_frames)
                
                # Retransmit the lost frame
                print(f"Frame {frame_num}: Seq No. {seq_num} (Retransmit) ACK {self.get_ack_num(seq_num)}")
                lost_set.remove(frame_num)
                
                # Continue with next frames (they would have been sent but need ACK from lost frame first)
                frame_num += 1
                
                # Show a few more frames after retransmission
                count = 0
                while frame_num < window_end and count < 3:
                    seq = self.get_seq_num(frame_num)
                    if frame_num not in lost_set:
                        print(f"Frame {frame_num}: Seq No. {seq} (Retransmit) ACK {self.get_ack_num(seq)}")
                        frame_num += 1
                        count += 1
                    else:
                        break
            else:
                # Frame is successfully transmitted
                ack_num = self.get_ack_num(seq_num)
                print(f"Frame {frame_num}: Seq No. {seq_num} ACK {ack_num}")
                frame_num += 1
        
        print("=" * 70)
        print("Transmission complete!\n")
    
    def selective_repeat(self, frames, lost_frames):
        """Simulate Selective-Repeat ARQ"""
        print(f"\nSelective-Repeat ARQ (Window Size = {self.WINDOW_SIZE}; Sequence Number 0 to {self.MAX_SEQ})")
        print("=" * 70)
        
        total_frames = len(frames)
        lost_set = set(lost_frames)
        
        frame_num = 0
        
        while frame_num < total_frames:
            seq_num = self.get_seq_num(frame_num)
            
            if frame_num in lost_set:
                # Frame is lost
                print(f"Frame {frame_num}: Seq No. {seq_num} (Loss) -")
                
                # Next frame detects out-of-order and sends NACK
                if frame_num + 1 < total_frames:
                    next_frame = frame_num + 1
                    next_seq = self.get_seq_num(next_frame)
                    print(f"Frame {next_frame}: Seq No. {next_seq} NACK {seq_num}")
                    
                    # Immediately retransmit the lost frame
                    print(f"Frame {frame_num}: Seq No. {seq_num} (Retransmit) ACK {self.get_ack_num(seq_num)}")
                    lost_set.remove(frame_num)
                    
                    # Continue with the next frame (which was already sent above)
                    frame_num = next_frame + 1
                else:
                    # Lost frame at the end
                    print(f"Frame {frame_num}: Seq No. {seq_num} (Retransmit) ACK {self.get_ack_num(seq_num)}")
                    lost_set.remove(frame_num)
                    frame_num += 1
            else:
                # Frame is successfully transmitted
                ack_num = self.get_ack_num(seq_num)
                print(f"Frame {frame_num}: Seq No. {seq_num} ACK {ack_num}")
                frame_num += 1
        
        print("=" * 70)
        print("Transmission complete!\n")
    
    def run(self):
        """Main execution method"""
        print("=" * 70)
        print("ARQ Flow Control Simulator")
        print("=" * 70)
        
        # Get filename
        while True:
            try:
                filename = input("\nWhat is the input file name? ")
                if not filename.strip():
                    print("Error: Filename cannot be empty!")
                    continue
                if not os.path.exists(filename):
                    print(f"Error: File '{filename}' does not exist!")
                    continue
                break
            except KeyboardInterrupt:
                print("\n\nProgram interrupted by user. Exiting...")
                sys.exit(0)
        
        # Get algorithm choice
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
            print("\nReading file...")
            data = self.read_file(filename)
            
            # Chop into frames
            print("Chopping into frames...")
            frames = self.chop_into_frames(data)
            total_frames = len(frames)
            
            print(f"\nThe total number of frames to be transmitted is {total_frames}.")
            
            # Generate lost frames
            lost_frames = self.generate_lost_frames(total_frames)
            lost_str = ", ".join([f"Frame {f}" for f in lost_frames])
            print(f"The loss frames are {lost_str}.")
            
            # Run selected algorithm
            if choice == '1':
                self.go_back_n(frames, lost_frames)
            else:
                self.selective_repeat(frames, lost_frames)
                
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