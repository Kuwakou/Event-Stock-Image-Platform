from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DecimalField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from flask_wtf.file import FileField, FileRequired, FileAllowed

ALLOWED = ['jpg','jpeg','png','webp','gif']

class VendorUploadFormDB(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description', validators=[Optional()])
    event_id = SelectField('Event', coerce=int, validators=[DataRequired()])
    resolution = SelectField('Resolution', choices=[
        ('6000x4000','6000x4000'),
        ('4096x2731','4096x2731'),
        ('4000x2667','4000x2667'),
        ('3840x2160','3840x2160'),
        ('2048x2048','2048x2048'),
    ], validators=[DataRequired()])
    fmt = SelectField('Format', choices=[('jpg','JPG'),('png','PNG'),('webp','WEBP')], validators=[DataRequired()])
    price = DecimalField('Price', places=2, validators=[Optional(), NumberRange(min=0)])
    image = FileField('Image', validators=[FileRequired(), FileAllowed(ALLOWED, 'Images only!')])
    submit = SubmitField('Upload Item')

class VendorEditFormDB(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description', validators=[Optional()])
    event_id = SelectField('Event', coerce=int, validators=[DataRequired()])
    resolution = SelectField('Resolution', choices=[
        ('6000x4000','6000x4000'),
        ('4096x2731','4096x2731'),
        ('4000x2667','4000x2667'),
        ('3840x2160','3840x2160'),
        ('2048x2048','2048x2048'),
    ], validators=[DataRequired()])
    fmt = SelectField('Format', choices=[('jpg','JPG'),('png','PNG'),('webp','WEBP')], validators=[DataRequired()])
    price = DecimalField('Price', places=2, validators=[Optional(), NumberRange(min=0)])
    image = FileField('Image', validators=[FileAllowed(ALLOWED, 'Images only!')])
    submit = SubmitField('Save changes')
