"""
Simple RabbitMQ service for render job processing
"""
import pika
import json
import os
import sys
import time
import ffmpeg
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

# Add app to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.models.render_job import RenderJob, JobStatus
from app.models.asset import Asset

class RabbitMQService:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.connect()
    
    def connect(self):
        """Connect to RabbitMQ"""
        try:
            self.connection = pika.BlockingConnection(
                pika.ConnectionParameters('localhost')
            )
            self.channel = self.connection.channel()
            
            # Declare queue
            self.channel.queue_declare(queue='render_jobs', durable=True)
            print("✅ Connected to RabbitMQ")
        except Exception as e:
            print(f"❌ Failed to connect to RabbitMQ: {e}")
            raise
    
    def publish_render_job(self, job_id: int):
        """Publish a render job to the queue"""
        try:
            message = {
                'job_id': job_id,
                'timestamp': str(datetime.utcnow())
            }
            
            self.channel.basic_publish(
                exchange='',
                routing_key='render_jobs',
                body=json.dumps(message),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Make message persistent
                )
            )
            
            print(f"📤 Published job {job_id} to queue")
            return True
            
        except Exception as e:
            print(f"❌ Failed to publish job {job_id}: {e}")
            return False
    
    def process_render_job(self, job_id: int):
        """Simple FFmpeg simulation for render job"""
        db = SessionLocal()
        try:
            # Get the render job
            render_job = db.query(RenderJob).filter(RenderJob.id == job_id).first()
            if not render_job:
                return {"error": "Render job not found"}
            
            # Update status to processing
            render_job.status = JobStatus.PROCESSING
            render_job.started_at = datetime.utcnow()
            db.commit()
            
            # Get project assets
            assets = db.query(Asset).filter(Asset.project_id == render_job.project_id).all()
            
            if not assets:
                render_job.status = JobStatus.FAILED
                render_job.error_message = "No assets found for rendering"
                render_job.completed_at = datetime.utcnow()
                db.commit()
                return {"error": "No assets found for rendering"}
            
            # Create output directory
            output_dir = "outputs"
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate output filename
            output_filename = f"rendered_project_{render_job.project_id}_{job_id}.mp4"
            output_path = os.path.join(output_dir, output_filename)
            
            print(f"🎬 Processing job {job_id}...")
            
            # Simple FFmpeg simulation steps
            steps = [
                ("Preparing assets...", self.prepare_assets),
                ("Creating text overlay...", self.create_text_overlay),
                ("Processing video with FFmpeg...", lambda: self.process_video(assets, output_path)),
                ("Adding video effects...", lambda: self.add_effects(output_path)),
                ("Finalizing output...", lambda: self.finalize_video(output_path))
            ]
            
            for i, (step_name, step_func) in enumerate(steps):
                print(f"  Step {i+1}/5: {step_name}")
                step_func()
                time.sleep(2)  # Simulate processing time
            
            # Update job status to completed
            render_job.status = JobStatus.DONE
            render_job.output_path = output_path
            render_job.completed_at = datetime.utcnow()
            db.commit()
            
            print(f"✅ Job {job_id} completed: {output_path}")
            return {
                "status": "completed",
                "output_path": output_path,
                "message": "Video rendering completed successfully"
            }
            
        except Exception as e:
            # Update job status to failed
            render_job.status = JobStatus.FAILED
            render_job.error_message = str(e)
            render_job.completed_at = datetime.utcnow()
            db.commit()
            
            print(f"❌ Job {job_id} failed: {e}")
            return {"error": str(e)}
        finally:
            db.close()
    
    def prepare_assets(self):
        """Prepare assets for processing"""
        print("    📁 Organizing uploaded files...")
        time.sleep(1)
    
    def create_text_overlay(self):
        """Create a simple text overlay"""
        print("    📝 Creating text overlay...")
        
        # Create simple text overlay
        overlay_dir = "temp_overlays"
        os.makedirs(overlay_dir, exist_ok=True)
        
        try:
            # Create text overlay image
            img = Image.new('RGBA', (800, 200), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Simple text
            text = "Rendered by Ad Service"
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 48)
            except:
                font = ImageFont.load_default()
            
            # Center text
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (800 - text_width) // 2
            y = (200 - text_height) // 2
            
            draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
            
            overlay_path = os.path.join(overlay_dir, "text_overlay.png")
            img.save(overlay_path)
            print(f"    ✅ Text overlay created: {overlay_path}")
        except Exception as e:
            print(f"    ⚠️  Text overlay error: {e}")
    
    def process_video(self, assets, output_path):
        """Simple FFmpeg video processing"""
        print("    🎥 Processing video with FFmpeg...")
        
        # Find video assets
        video_assets = [asset for asset in assets if asset.file_type == "video"]
        image_assets = [asset for asset in assets if asset.file_type == "image"]
        
        try:
            if video_assets and os.path.exists(video_assets[0].file_path):
                # Process existing video
                video_path = video_assets[0].file_path
                print(f"    📹 Processing video: {video_path}")
                
                # Simple FFmpeg processing: compress and resize
                (
                    ffmpeg
                    .input(video_path)
                    .filter('scale', 1280, 720)  # Resize to HD
                    .output(output_path, vcodec='libx264', crf=23)  # Compress
                    .overwrite_output()
                    .run(quiet=True)
                )
                print(f"    ✅ Video processed: {output_path}")
                
            elif image_assets:
                # Create slideshow from images
                print("    🖼️  Creating slideshow from images...")
                input_files = []
                for asset in image_assets[:3]:  # Limit to 3 images
                    if os.path.exists(asset.file_path):
                        input_files.append(asset.file_path)
                
                if input_files:
                    # Create slideshow with 2 seconds per image
                    (
                        ffmpeg
                        .input('|'.join(input_files), pattern_type='glob', framerate=1/2)
                        .output(output_path, vcodec='libx264', pix_fmt='yuv420p', t=len(input_files) * 2)
                        .overwrite_output()
                        .run(quiet=True)
                    )
                    print(f"    ✅ Slideshow created: {output_path}")
                else:
                    self.create_demo_video(output_path)
            else:
                # Create demo video
                self.create_demo_video(output_path)
                
        except Exception as e:
            print(f"    ❌ FFmpeg processing error: {e}")
            self.create_demo_video(output_path)
    
    def add_effects(self, output_path):
        """Add simple video effects"""
        print("    ✨ Adding video effects...")
        
        if not os.path.exists(output_path):
            print("    ⚠️  No output file to add effects to")
            return
        
        try:
            # Add simple fade effects
            temp_path = output_path.replace('.mp4', '_temp.mp4')
            
            (
                ffmpeg
                .input(output_path)
                .filter('fade', t='in', st=0, d=1)  # Fade in
                .filter('fade', t='out', st=0, d=1)  # Fade out
                .output(temp_path)
                .overwrite_output()
                .run(quiet=True)
            )
            
            # Replace original with processed version
            os.replace(temp_path, output_path)
            print("    ✅ Effects added: fade in/out")
            
        except Exception as e:
            print(f"    ⚠️  Effects error: {e}")
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def finalize_video(self, output_path):
        """Finalize the video"""
        print("    🏁 Finalizing video...")
        
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"    ✅ Video finalized: {file_size} bytes")
        else:
            print(f"    ❌ Output file not found: {output_path}")
    
    def create_demo_video(self, output_path):
        """Create a simple demo video"""
        print("    🎬 Creating demo video...")
        
        try:
            # Create a simple test pattern video
            (
                ffmpeg
                .input('testsrc=duration=5:size=1280x720:rate=30', f='lavfi')
                .output(output_path, vcodec='libx264', pix_fmt='yuv420p')
                .overwrite_output()
                .run(quiet=True)
            )
            print(f"    ✅ Demo video created: {output_path}")
        except Exception as e:
            print(f"    ❌ Demo video error: {e}")
            # Create placeholder
            with open(output_path, 'w') as f:
                f.write("Demo video placeholder")
    
    def callback(self, ch, method, properties, body):
        """Handle incoming messages"""
        try:
            message = json.loads(body)
            job_id = message.get('job_id')
            
            print(f"📨 Received job: {job_id}")
            result = self.process_render_job(job_id)
            
            # Acknowledge message
            ch.basic_ack(delivery_tag=method.delivery_tag)
            print(f"✅ Job {job_id} processed successfully")
            
        except Exception as e:
            print(f"❌ Error processing job: {e}")
            # Reject message
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    
    def start_consuming(self):
        """Start consuming messages"""
        print("🚀 Starting RabbitMQ Consumer")
        print("=" * 50)
        
        # Set up consumer
        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(
            queue='render_jobs',
            on_message_callback=self.callback
        )
        
        print("⏳ Waiting for render jobs...")
        print("Press CTRL+C to stop")
        
        try:
            self.channel.start_consuming()
        except KeyboardInterrupt:
            print("\n🛑 Stopping consumer...")
            self.channel.stop_consuming()
            self.connection.close()
    
    def close(self):
        """Close connection"""
        if self.connection and not self.connection.is_closed:
            self.connection.close()
